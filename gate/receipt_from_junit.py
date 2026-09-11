"""Capture candidate commands outside their container and build a runner-recorded checks receipt."""

import argparse
import json
import os
import subprocess
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path


def junit_tests(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError("JUnit report is not a regular file")
    if path.stat().st_size > 10_000_000:
        raise ValueError("JUnit report exceeds 10 MB")
    root = ET.parse(path).getroot()
    if root.tag not in ("testsuites", "testsuite"):
        raise ValueError("not a JUnit report")
    cases = []
    for case in root.iter("testcase"):
        name = case.get("name")
        if not name:
            raise ValueError("JUnit testcase has no name")
        outcome = ("failed" if case.find("failure") is not None or case.find("error") is not None
                   else "skipped" if case.find("skipped") is not None else "passed")
        cases.append({"name": name, "outcome": outcome})
    return {"collected": len(cases), **{key: sum(c["outcome"] == key for c in cases)
            for key in ("passed", "failed", "skipped")}, "cases": cases}


def git_identity(candidate):
    def git(*args):
        return subprocess.check_output(["git", "-c", "core.fsmonitor=false", "-C", str(candidate),
                                        *args], text=True).strip()

    return {"commit": git("rev-parse", "HEAD"), "tree": git("rev-parse", "HEAD^{tree}"),
            "dirty": bool(git("status", "--porcelain", "--untracked-files=all"))}


def build_receipt(junit, identity, contract, commands, exits, started, ended, session):
    receipt = {"stage": "checks", **identity, "contract": contract, "model_id": "unreported",
               "session_id": session, "command": json.dumps(commands), "started": started,
               "ended": ended, "setup_exit_status": exits["setup"], "lint_exit_status": exits["lint"],
               "exit_status": exits["tests"]}
    try:
        receipt["tests"] = junit_tests(junit)
    except (OSError, ValueError, ET.ParseError) as exc:
        receipt["tests"] = {"collected": 0, "passed": 0, "failed": 0, "skipped": 0, "cases": []}
        receipt["report_error"] = str(exc)
    return receipt


def run_commands(candidate, commands, logs):
    """Mount read-only candidate and host-owned reports; no token, environment, or gate code."""
    if os.path.lexists(candidate / "reports"):
        raise ValueError("reports path exists in candidate")
    reports = logs.resolve() / "reports"
    if reports.is_relative_to(candidate.resolve()):
        raise ValueError("reports output must be outside candidate")
    reports.mkdir(parents=True)
    # Root-in-container with --cap-drop=ALL needs this to write /work/reports. World-writable is
    # acceptable only because the runner host is ephemeral and single-tenant for this job; a
    # persistent or shared host would need a narrower fix (e.g. a matched container UID).
    os.chmod(reports, 0o777)
    (candidate / "reports").mkdir()
    container, exits = None, dict.fromkeys(commands, 125)
    try:
        container = subprocess.check_output([
            "docker", "run", "--detach", "--rm", "--cap-drop=ALL",
            "--security-opt=no-new-privileges", "--pids-limit=512",
            "--volume", f"{candidate}:/work:ro", "--volume", f"{reports}:/work/reports",
            "--env", "RUFF_CACHE_DIR=/tmp/ruff", "--env", "PYTEST_ADDOPTS=-p no:cacheprovider",
            "--workdir", "/work", "python:3.12", "sleep", "infinity"
        ], text=True).strip()
        for name, command in commands.items():
            with (logs / f"{name}.log").open("w") as log:
                exits[name] = subprocess.run(["docker", "exec", container, "sh", "-c", command],
                                              stdout=log, stderr=subprocess.STDOUT,
                                              timeout=900, check=False).returncode
                exits[name] = exits[name] if exits[name] >= 0 else 128 - exits[name]
    except (OSError, subprocess.SubprocessError) as exc:
        (logs / "runner-error.log").write_text(str(exc))
    finally:
        if container:
            subprocess.run(["docker", "rm", "--force", container], capture_output=True, check=False)
    try:
        (candidate / "reports").rmdir()  # Leave no trace of the mountpoint for a later run.
    except OSError:
        pass  # Non-empty (candidate wrote into it) or already gone; leave for diagnosis.
    return exits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--logs", type=Path, required=True)
    args = parser.parse_args()
    candidate = args.candidate.resolve()
    identity = git_identity(candidate)
    contract = json.loads(args.contract.read_text())
    commands = {name: os.environ[f"{name.upper()}_COMMAND"] for name in ("setup", "lint", "tests")}
    started = datetime.now(UTC).isoformat()
    junit, report_error = args.logs.resolve() / "reports/junit.xml", None
    try:
        exits = run_commands(candidate, commands, args.logs)
    except (ValueError, OSError) as exc:
        report_error, exits = str(exc), dict.fromkeys(commands, 125)
    ended = datetime.now(UTC).isoformat()
    try:
        after = git_identity(candidate)
        identity["dirty"] |= after != identity
    except (OSError, subprocess.SubprocessError):
        identity["dirty"] = True
    if not junit.resolve().is_relative_to(args.logs.resolve() / "reports"):
        junit = args.logs / "invalid-report-path"  # Never follow a candidate symlink outside its mount.
    receipt = build_receipt(junit, identity, contract, commands, exits, started, ended,
                            f"github:{os.environ['GITHUB_RUN_ID']}:{os.environ['GITHUB_RUN_ATTEMPT']}:checks")
    if report_error:
        receipt["report_error"] = report_error
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
