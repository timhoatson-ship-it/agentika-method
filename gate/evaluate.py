"""Completion gate v0: pure policy functions and a small, fail-closed GitHub adapter."""

import argparse
import hashlib
import html
import json
import os
import re
import unicodedata
import urllib.request
from datetime import datetime
from fnmatch import fnmatchcase
from pathlib import Path

STAGES = ("checks", "review", "verify", "adversarial")
REF = re.compile(r"Contract: (CHG-\d+) v(\d+) \(#(\d+)\)")
ID = r"[A-Z]{1,3}\d{1,3}"


FENCE_OPEN = re.compile(r"^[ \t]*(`{3,}|~{3,})")
COMMENT = re.compile(r"(?s)<!--.*?-->")
HIDDEN_TAGS = ("details", "script", "style")
TAG_EVENT = re.compile(r"(?is)<(?:(details|script|style)\b[^>]*|/(details|script|style)\s*)>")
UNTERMINATED_TAG = re.compile(r"(?is)<(?:details|script|style)\b(?![^>]*>)")
CODE_SPAN = re.compile(r"(`+)(?:(?!\1)[^\n])*?\1")


def _hide_fences(text):
    # T1c: any indent opens a fence — GitHub's <=3-space ceiling is not replicated, so a farther-
    # indented fence still hides its contents (failing closed is safe). A closer needs the same
    # character repeated at least as many times as the opener, with nothing but trailing
    # whitespace after it; a closer with trailing text does not match and is not a closer. An
    # opener with no such closer anywhere below it hides everything to the end of the body, the
    # same as an unterminated comment.
    lines, out, i = text.split("\n"), [], 0
    while i < len(lines):
        opener = FENCE_OPEN.match(lines[i])
        if opener:
            char, length = opener.group(1)[0], len(opener.group(1))
            closer = re.compile(rf"^[ \t]*{re.escape(char)}{{{length},}}[ \t]*$")
            j = next((k for k in range(i + 1, len(lines)) if closer.match(lines[k])), None)
            if j is None:
                break  # Unclosed: everything from here to the end of the body is hidden.
            i = j + 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def _visible(text):
    # HTML comments strip first, replaced with a single space rather than removed outright, so a
    # fragment split by a comment (`</det<!-- x -->ails>`) cannot rejoin into a real closing tag
    # (a terminated block is fully removed; an unterminated `<!--` hides to end, per GitHub).
    # T1b: inline code spans (backtick runs of any length, matched pairs on one line) and lines
    # indented 4+ spaces or a tab (already outside any fence, stripped before this runs) render as
    # literal text on GitHub, so a `</details>` sitting inside one is not a real closer; their
    # content is blanked with spaces of the same length, keeping every offset used below aligned.
    # Tag events (<details>/<script>/<style> openers and closers) are then scanned over the whole
    # remaining text with `finditer`, not per line, so an opener split across lines
    # (`<details\n open>`) is still recognised. A <script>/<style> region is opaque once open:
    # every event for a *different* tag inside it (including a decoy closer for an outer
    # <details>) is ignored until that script/style tag's own closer is reached, matching how a
    # browser scans raw-text elements only for their own end tag; nesting of the *same* tag still
    # counts normally, so a nested <script> or <details> block does not end the outer one early.
    # T1: the depth transition for each event applies from the *line containing its match.start()*
    # on, not from match.end(): a multi-line opener (e.g. `<script\n...\n>`) must hide its own
    # first line onward, not only the lines after the `>` that finally closes the opening tag. An
    # opener with no `>` anywhere later in the text never matches TAG_EVENT at all — GitHub still
    # treats it as an open, unterminated tag hiding to the end of the body, same as a fence.
    text = COMMENT.sub(" ", text)
    start = re.search("<!--", text)
    text = text[:start.start()] if start else text

    text = CODE_SPAN.sub(lambda m: " " * len(m.group(0)), text)
    text = "\n".join(" " * len(line) if line.startswith(("    ", "\t")) else line
                     for line in text.split("\n"))

    def line_of(offset):
        return text.count("\n", 0, offset)

    depth = dict.fromkeys(HIDDEN_TAGS, 0)
    events = []  # (line index of match.start(), depth snapshot taken once the event applies)
    for match in TAG_EVENT.finditer(text):
        opener, closer = match.group(1), match.group(2)
        tag = (opener or closer).lower()
        if tag not in ("script", "style") and (depth["script"] or depth["style"]):
            continue  # A decoy tag sitting inside open <script>/<style> raw text is not real.
        depth[tag] += 1 if opener else -1 if depth[tag] else 0
        events.append((line_of(match.start()), dict(depth)))
    unterminated = min((line_of(m.start()) for m in UNTERMINATED_TAG.finditer(text)), default=None)

    lines, index, state = [], 0, dict.fromkeys(HIDDEN_TAGS, 0)
    for i, line in enumerate(text.split("\n")):
        while index < len(events) and events[index][0] <= i:
            state = events[index][1]
            index += 1
        if not any(state.values()) and (unterminated is None or i < unterminated):
            lines.append(line)
    return "\n".join(lines)


def parse_contract_line(body):
    # A raw candidate is any line that fully matches the format anywhere in the body; more than
    # one is ambiguous. The single candidate must also survive hiding of fenced code (```/~~~
    # that open a line), <!--/<details>/<script>/<style> blocks, inline code spans and indented
    # code lines to be accepted, so a line GitHub would not render is never the reference. This
    # check is element-aware for details/script/style with line granularity; it does not replicate
    # GitHub's Markdown renderer, so a hiding shape outside this model is a known residual and
    # closing it relies on the PR author being trusted rather than on this parser.
    raw = (body or "").replace("\r\n", "\n").replace("\r", "\n")  # Normalise CRLF and lone CR.
    visible = _visible(_hide_fences(raw))
    raw_lines = [line.strip() for line in raw.split("\n") if REF.fullmatch(line.strip())]
    lines = [line.strip() for line in visible.split("\n") if REF.fullmatch(line.strip())]
    if len(raw_lines) > 1:
        raise ValueError(f"contract reference ambiguous: {len(raw_lines)} candidate lines")
    match = REF.fullmatch(lines[0]) if len(lines) == 1 and len(raw_lines) == 1 else None
    if not match:
        raise ValueError("contract reference missing or malformed")
    return match[1], match[2], int(match[3])


def digest(body):
    return hashlib.sha256(body.replace("\r\n", "\n").rstrip("\n").encode()).hexdigest()


def timestamp(value):
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    return result


def section(body, number):
    match = re.search(rf"(?ms)^## {number}\. [^\n]*\n(.*?)(?=^## |\Z)", body)
    if not match:
        raise ValueError(f"contract section {number} missing")
    return match[1]


def contract_policy(body, config):
    ids = list(dict.fromkeys(re.findall(rf"(?m)^\|\s*({ID})\s*\|", section(body, 2))))
    risk = re.search(r"Risk:\s*(Low|Medium|High)\b", section(body, 7))
    if not ids or not risk:
        raise ValueError("contract acceptance IDs or risk missing")
    required = set(config["required_stages"][risk[1]]) | {"checks", "review", "verify"}
    if risk[1] == "High":
        required.add("adversarial")
    required.update(re.findall(r"\b(checks|review|verify|adversarial)\b", section(body, 7)))
    return ids, [stage for stage in STAGES if stage in required]


def validate_receipt(receipt):
    """Reject malformed data before policy evaluation; return the validated object."""
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    require(isinstance(receipt, dict), "receipt must be an object")
    for key in ("stage", "commit", "tree", "model_id", "session_id", "command", "started", "ended"):
        require(isinstance(receipt.get(key), str) and bool(receipt[key].strip()), f"invalid {key}")
    require(receipt["stage"] in STAGES, "invalid stage")
    for key in ("commit", "tree"):
        require(bool(re.fullmatch(r"[0-9a-f]{40}", receipt[key])), f"invalid {key}")
    require(type(receipt.get("dirty")) is bool, "invalid dirty")
    require(type(receipt.get("exit_status")) is int and receipt["exit_status"] >= 0,
            "invalid exit_status")
    require(timestamp(receipt["ended"]) >= timestamp(receipt["started"]), "invalid timestamps")
    contract = receipt.get("contract")
    require(isinstance(contract, dict), "invalid contract")
    require(bool(re.fullmatch(r"CHG-\d+", str(contract.get("id", "")))), "invalid contract id")
    require(bool(re.fullmatch(r"\d+", str(contract.get("version", "")))), "invalid version")
    require(bool(re.fullmatch(r"[0-9a-f]{64}", str(contract.get("digest", "")))), "invalid digest")
    require(receipt.get("status", "complete") in ("complete", "unavailable"), "invalid status")
    if receipt["stage"] == "checks":
        for key in ("lint_exit_status", "setup_exit_status"):
            require(type(receipt.get(key)) is int and receipt[key] >= 0, f"invalid {key}")
        tests = receipt.get("tests")
        require(isinstance(tests, dict), "invalid tests")
        cases = tests.get("cases")
        require(isinstance(cases, list), "invalid test cases")
        for case in cases:
            require(isinstance(case, dict) and isinstance(case.get("name"), str)
                    and bool(case["name"])
                    and case.get("outcome") in ("passed", "failed", "skipped"), "invalid testcase")
        for key in ("collected", "passed", "failed", "skipped"):
            expected = len(cases) if key == "collected" else sum(c["outcome"] == key for c in cases)
            require(type(tests.get(key)) is int and tests[key] == expected, f"invalid {key} count")
    elif receipt["stage"] == "verify":
        require(isinstance(receipt.get("results"), list), "invalid results")
        for result in receipt["results"]:
            require(isinstance(result, dict)
                    and bool(re.fullmatch(ID, str(result.get("acceptance_id", ""))))
                    and result.get("result") in ("PASS", "FAIL", "NOT_VERIFIED")
                    and result.get("category") in ("observed", "judged", "not_verified"),
                    "invalid verification result")
    else:
        require(isinstance(receipt.get("findings"), list), "invalid findings")
        for finding in receipt["findings"]:
            require(isinstance(finding, dict) and isinstance(finding.get("id"), str)
                    and bool(finding["id"]) and finding.get("severity") in
                    ("Blocker", "Major", "Minor", "Critical", "High", "Medium", "Low", "Info")
                    and type(finding.get("resolved")) is bool, "invalid finding")
    return receipt


def unedited(comment, kind, ignored):
    created, updated = comment.get("created_at"), comment.get("updated_at")
    if created and updated and created == updated:
        return True
    reason = "edited after posting" if created and updated else "missing timestamps"
    ignored.append(f"{kind} comment {reason}; ignored")
    return False


def parse_receipts(comments, checks, submitters, head, tree):
    candidates = [("checks", checks)] if checks is not None else []
    errors, current = {}, {stage: [] for stage in STAGES}
    for comment in comments:
        if comment["user"]["login"].lower() not in {s.lower() for s in submitters}:
            continue
        if "```receipt" not in comment["body"]:
            continue
        created, updated = comment.get("created_at"), comment.get("updated_at")
        edited = not (created and updated and created == updated)
        blocks = re.findall(r"(?ms)^```receipt\s*\n(.*?)^```\s*$", comment["body"])
        if not blocks:
            errors.setdefault("unknown", []).append("receipt parse error: unclosed receipt fence")
            continue
        def fail_closed_all(reason):
            # The declared stage cannot be determined (unparseable body or unnamed/unknown
            # stage); an edited receipt is untrusted regardless of content, so every
            # receipt-bearing stage fails closed rather than only the one it claims to be.
            for other in STAGES:
                if other != "checks":
                    errors.setdefault(other, []).append(reason)
                    errors.setdefault("invalid_current", []).append(other)

        for block in blocks:
            try:
                value = json.loads(block)
            except ValueError as exc:
                if edited:
                    fail_closed_all("receipt comment edited after posting and unparseable; "
                                    "stages fail closed")
                else:
                    errors.setdefault("unknown", []).append(f"receipt parse error: {exc}")
                continue
            stage = value.get("stage", "unknown") if isinstance(value, dict) else "unknown"
            stage = stage if isinstance(stage, str) and stage in STAGES else "unknown"
            if edited:
                # An edited or undated receipt comment cannot be trusted, current head or not:
                # its content (including `commit`) is never read to decide anything; fail the
                # declared stage closed, or every stage when unknown. "checks" is included here,
                # not skipped: it is never legitimate from a comment, but must still be reported.
                if stage != "unknown":
                    errors.setdefault(stage, []).append(
                        f"{stage} receipt comment edited after posting; stage fails closed")
                    errors.setdefault("invalid_current", []).append(stage)
                else:
                    fail_closed_all("receipt comment edited after posting and unparseable; "
                                    "stages fail closed")
                continue
            if stage == "checks":  # Checks are accepted only from the workflow artifact.
                continue
            candidates.append((stage, value))
    for stage, value in candidates:
        if isinstance(value, dict) and value.get("commit") not in (None, head):
            errors.setdefault(stage, []).append("evidence stale")
            continue
        try:
            receipt = validate_receipt(value)
            if receipt["stage"] != stage:
                raise ValueError("wrong receipt stage")
            if receipt["dirty"] or receipt["tree"] != tree:
                errors.setdefault(stage, []).append("evidence stale")
                errors.setdefault("invalid_current", []).append(stage)
            else:
                current[stage].append(receipt)
        except (ValueError, TypeError, KeyError) as exc:
            errors.setdefault(stage, []).append(f"receipt parse error: {exc}")
            errors.setdefault("invalid_current", []).append(stage)
    return current, errors


def baseline_exceptions(comments, owners, ignored):
    exceptions = {}
    for comment in comments:
        if comment["user"]["login"].lower() in {o.lower() for o in owners}:
            match = re.fullmatch(r"Baseline exception: (\S+)\s+[-—–]\s+(.+)",
                                 comment["body"].strip())
            if match and unedited(comment, "baseline exception", ignored):
                exceptions[match[1].upper()] = comment["body"].strip()
    return exceptions


def names_id(name, acceptance_id):
    return bool(re.search(rf"(?<![a-z0-9]){re.escape(acceptance_id)}(?![a-z0-9])", name, re.IGNORECASE))


def normalize_path(path):
    # NFKC-normalise and lower() the path only (patterns stay lower-case by convention); strip
    # trailing spaces/tabs/dots per segment and drop empty/"." segments, collapsing "//" and "./".
    segments = (s.rstrip(" \t.") for s in unicodedata.normalize("NFKC", path).lower().split("/"))
    return "/".join(s for s in segments if s not in ("", "."))


def checks_failures(receipt, ids, exceptions):
    failures, excused, tests = [], set(), receipt["tests"]
    if receipt["setup_exit_status"]:
        failures.append("setup failed")
    if receipt["lint_exit_status"]:
        if "LINT" in exceptions:
            excused.add("LINT")
        else:
            failures.append("lint failed")
    if tests["collected"] == 0:
        failures.append("no tests collected")
    if receipt.get("report_error"):
        failures.append(f"test report missing or malformed: {receipt['report_error']}")
    def excepted(case):
        matched = {key for key in exceptions if re.fullmatch(ID, key) and names_id(case["name"], key)}
        if not matched or any(names_id(case["name"], key) for key in ids if key not in exceptions):
            return False
        excused.update(matched)
        return True
    unexcused = [c for c in tests["cases"] if c["outcome"] == "failed" and not excepted(c)]
    if unexcused:
        failures.append("tests failed: " + ", ".join(c["name"] for c in unexcused))
    if receipt["exit_status"] not in (0, 1) or (receipt["exit_status"] == 1 and not tests["failed"]):
        failures.append("test job did not run to completion")
    for key in ids:
        dedicated = [case for case in tests["cases"] if names_id(case["name"], key)
                    and not any(names_id(case["name"], other) for other in ids if other != key)]
        skipped = [case["name"] for case in dedicated if case["outcome"] == "skipped"]
        if skipped:
            # A skipped dedicated case fails the rule even if another dedicated case for the
            # same ID passed: a passing sibling must not silently excuse the skip.
            if key in exceptions:
                excused.add(key)
            else:
                failures.append(f"mandatory acceptance ID {key} skipped: " + ", ".join(skipped))
        elif not any(case["outcome"] == "passed" for case in dedicated):
            if key in exceptions:
                excused.add(key)
            else:
                failures.append(f"mandatory acceptance ID {key} has no dedicated test")
    return failures, excused


def protected_approval(pr, timeline, reviews, owners):
    owners = {o.lower() for o in owners}
    label_events = [(i, e) for i, e in enumerate(timeline)
                    if e.get("event") in ("labeled", "unlabeled")
                    and e.get("label", {}).get("name") == "gate-change-approved"]
    last_push = max((i for i, e in enumerate(timeline)
                    if e.get("event") in ("committed", "head_ref_force_pushed")), default=-1)
    label_ok = (any(x["name"] == "gate-change-approved" for x in pr["labels"])
                and label_events and label_events[-1][1]["event"] == "labeled"
                and label_events[-1][1]["actor"]["login"].lower() in owners)
    predates = bool(label_ok and label_events[-1][0] < last_push)
    latest = {}
    for review in reviews:
        if review["state"] != "COMMENTED":
            latest[review["user"]["login"].lower()] = review
    return bool((label_ok and not predates) or any(user in owners and r["state"] == "APPROVED"
                               and r["commit_id"] == pr["head"]["sha"]
                               for user, r in latest.items())), predates


def evaluate(state, checks, config):
    """Return eight (rule, satisfied, reason) tuples, never reading job conclusions."""
    pr, issue = state["pr"], state["issue"]
    head = pr["head"]["sha"]
    receipts, errors = parse_receipts(state["comments"], checks, config["receipt_submitters"],
                                      head, state["tree"])
    ignored_exceptions, ignored_approvals = [], []
    exceptions = baseline_exceptions(state["comments"], config["owners"], ignored_exceptions)
    rules, ids, required = [], [], list(STAGES)

    def record(rule, failures, success, ignored=()):
        reason = "; ".join(dict.fromkeys(failures)) if failures else success
        rules.append((rule, not failures, "; ".join([reason, *dict.fromkeys(ignored)])))

    failures = []
    try:
        contract_id, version, _ = parse_contract_line(pr["body"])
        body = issue["body"]
        header = body.split("\n## ", 1)[0]
        if (re.findall(r"\bVersion:\s*(\d+)\b", header) != [version]
                or re.findall(r"\bContract ID:\s*(CHG-\d+)\b", header) != [contract_id]):
            failures.append("contract mismatch")
        approvals = [timestamp(c["created_at"])
                     for c in state["approval_comments"]
                     if c["user"]["login"].lower() in {o.lower() for o in config["owners"]}
                     and c["body"].strip() == f"Approved v{version}"
                     and unedited(c, "approval", ignored_approvals)]
        if not approvals:
            failures.append("contract not approved by owner")
        elif any(timestamp(t) > max(approvals) for t in state["body_edits"]):
            failures.append("contract mismatch (edited after approval)")
        ids, required = contract_policy(body, config)
        for group in receipts.values():
            for receipt in group:
                c = receipt["contract"]
                if (c["id"], str(c["version"]), c["digest"]) != (contract_id, version, digest(body)):
                    failures.append("contract mismatch")
    except (ValueError, KeyError, TypeError) as exc:
        failures.append(str(exc))
    record("Contract", failures, "approved contract and receipt digests match", ignored_approvals)
    missing = []
    for stage in required:
        if not receipts[stage]:
            reason = ("independent review" if stage == "review" else stage) + f" not recorded for {head}"
            details = errors.get(stage, []) + errors.get("unknown", [])
            missing.append(reason + (": " + "; ".join(details) if details else ""))
        elif stage in errors.get("invalid_current", []):
            missing.append(f"{stage}: " + "; ".join(errors[stage]))
    if errors.get("unknown") and not any(not receipts[s] for s in required):
        missing.extend(errors["unknown"])
    record("Stages", missing, "all required stages recorded for head")
    checks = [checks_failures(r, ids, exceptions) for r in receipts["checks"]]
    excused = sorted({key for _, keys in checks for key in keys})
    record("Checks", [f for failures, _ in checks for f in failures]
           or ([] if checks else ["checks not recorded"]),
           (f"checks satisfied with baseline exception for {', '.join(excused)} "
            "(candidate-authored, not independently observed)") if excused else
           "lint and tests ran; exit statuses and report as produced by the candidate's own "
           "commands (candidate-authored, not independently observed)")
    findings = [f"{stage} finding {f['id']} is an unresolved Blocker"
                for stage in ("review", "adversarial") for r in receipts[stage]
                for f in r["findings"] if f["severity"] == "Blocker" and not f["resolved"]]
    findings += [f"{stage} exited with status {r['exit_status']}"
                 for stage in ("review", "adversarial") for r in receipts[stage] if r["exit_status"]]
    record("Review", findings or ([] if receipts["review"] else ["review not recorded"]),
           "no unresolved Blocker findings (agent-reported)")
    failures = []
    for receipt in receipts["verify"]:
        if receipt["exit_status"]:
            failures.append("verification did not complete successfully")
        for key in ids:
            results = [r for r in receipt["results"] if r["acceptance_id"] == key]
            if key not in exceptions and (not results or any(
                    r["result"] != "PASS" or r["category"] != "observed" for r in results)):
                failures.append(f"verification {key} is not PASS with category observed")
    record("Verify", failures or ([] if receipts["verify"] else ["verify not recorded"]),
           "all mandatory IDs observed PASS (agent-reported in v0)")
    # normalize_path: a differently-cased, trailing-spaced/dotted or NFKC-equivalent path can
    # still overwrite the protected file on checkout (e.g. a case-insensitive filesystem).
    paths = sorted({f[key] for f in state["files"] for key in ("filename", "previous_filename")
                    if key in f and any(fnmatchcase(normalize_path(f[key]), p)
                                        for p in config["protected_paths"])})
    approved, predates = protected_approval(pr, state["timeline"], state["reviews"], config["owners"])
    record("Protection", ["protected path changed without owner approval: " + ", ".join(paths)
                          + (" (label predates the current head)" if predates else "")]
           if paths and not approved
           else [], "protected changes approved by owner" if paths else "no protected paths changed")
    record("Fallbacks", [f"{stage} provider unavailable; absence is not a pass"
                         for stage, group in receipts.items() for r in group
                         if r.get("status") == "unavailable"], "no provider unavailable receipts")
    record("Baseline exceptions", [], "; ".join([*exceptions.values(), *dict.fromkeys(ignored_exceptions)])
           or "none")
    return rules


def render_summary(head, rules, receipts=(), ids=()):
    def cell(text):
        return html.escape(str(text)).replace("|", "&#124;").replace("\n", "<br>")

    lines = [f"Candidate: `{head}`", "", "| Rule | Result | Reason |", "|---|---|---|"]
    lines += [f"| {cell(rule)} | {'satisfied' if ok else 'failed'} | {cell(reason)} |"
              for rule, ok, reason in rules]
    receipts = list(receipts)
    cases = [c for r in receipts if r["stage"] == "checks" for c in r["tests"]["cases"]]
    def named(c):
        return cell(c["name"]) + ("" if c["outcome"] == "passed" else f" ({c['outcome']})")
    lines += [""] + [f"{cell(key)} ← " + (", ".join(named(c) for c in cases
                     if names_id(c["name"], key)) or "none") + "  " for key in ids]
    lines += ["", ("Checks: execution of candidate-authored commands recorded by the runner; "
                   "their honesty is not proven. Review / verify / adversarial: agent-reported; "
                   "model authorship is not attested in v0.")]
    lines += [f"{cell(r['stage'])}: model_id={cell(r['model_id'])}; "
              f"session_id={cell(r['session_id'])}." for r in receipts]
    return "\n".join(lines) + "\n"


class GitHub:
    def __init__(self, repository, token):
        self.repository, self.token = repository, token

    def request(self, path, data=None):
        url = "https://api.github.com" + (path if path == "/graphql" else
                                         f"/repos/{self.repository}/{path}")
        request = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                         headers={"Authorization": f"Bearer {self.token}",
                                                  "Accept": "application/vnd.github+json",
                                                  "X-GitHub-Api-Version": "2022-11-28"})
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
        if isinstance(result, dict) and result.get("errors"):
            raise ValueError("GitHub GraphQL query failed")
        return result

    def list(self, path):
        result, page = [], 1
        while True:
            rows = self.request(f"{path}?per_page=100&page={page}")
            result.extend(rows)
            if len(rows) < 100:
                return result
            page += 1

    def body_edits(self, number):
        owner, name = self.repository.split("/")
        query = """query($owner:String!, $name:String!, $number:Int!, $cursor:String) {
          repository(owner:$owner,name:$name) { issue(number:$number) {
            lastEditedAt userContentEdits(first:100,after:$cursor) {
              nodes { editedAt } pageInfo { hasNextPage endCursor }
            }
          } }
        }"""
        edits, cursor = [], None
        while True:
            issue = self.request("/graphql", {"query": query, "variables": {
                "owner": owner, "name": name, "number": number, "cursor": cursor
            }})["data"]["repository"]["issue"]
            if issue["lastEditedAt"]:
                edits.append(issue["lastEditedAt"])
            history = issue["userContentEdits"]
            edits.extend(node["editedAt"] for node in history["nodes"])
            if not history["pageInfo"]["hasNextPage"]:
                return edits
            cursor = history["pageInfo"]["endCursor"]


def load_state(client, number, pr=None):
    pr = pr or client.request(f"pulls/{number}")
    state = {"pr": pr, "issue": {}, "approval_comments": [], "body_edits": []}
    try:
        _, _, issue_number = parse_contract_line(pr["body"])
    except ValueError:
        pass  # Policy reports a missing reference; evaluate() renders the failure from here.
    else:
        state.update(issue=client.request(f"issues/{issue_number}"),
                     approval_comments=client.list(f"issues/{issue_number}/comments"),
                     body_edits=client.body_edits(issue_number))
    state["tree"] = client.request(f"git/commits/{pr['head']['sha']}")["tree"]["sha"]
    for key, path in (("comments", f"issues/{number}/comments"), ("files", f"pulls/{number}/files"),
                      ("reviews", f"pulls/{number}/reviews"), ("timeline", f"issues/{number}/timeline")):
        state[key] = client.list(path)
    if len(state["files"]) != pr["changed_files"]:
        raise ValueError("PR files incomplete; protected paths cannot be evaluated")
    return state


def publish(client, number, checks, config, mode, summary_path, expected_session=None):
    if mode not in ("fail", "warn"):
        raise ValueError("mode must be fail or warn")
    pr = client.request(f"pulls/{number}")
    head, body, labels, identities, ids = pr["head"]["sha"], pr["body"], list(pr["labels"]), [], []
    try:
        if (isinstance(checks, dict) and checks and expected_session
                and checks.get("session_id") != expected_session):
            raise ValueError("evidence stale: checks receipt is not from this workflow attempt")
        state = load_state(client, number, pr)
        rules = evaluate(state, checks, config)
        try:
            ids, _ = contract_policy(state["issue"]["body"], config)
        except (ValueError, KeyError):
            pass  # Keep the contract rule's failure when mandatory IDs cannot be displayed.
        groups, _ = parse_receipts(state["comments"], checks, config["receipt_submitters"],
                                    head, state["tree"])
        identities = [r for group in groups.values() for r in group]
        current = client.request(f"pulls/{number}")
        current_comments = client.list(f"issues/{number}/comments")
        current_reviews = client.list(f"pulls/{number}/reviews")
        # Compare the evidence actually evaluated, not only head and body: a comment, label
        # or review added mid-evaluation must not be silently missed (see G-P4). Compare only
        # the fields evaluation reads, not the raw payload: GitHub mutates fields such as a
        # comment's reaction counts without an updated_at change, which is not a real change.
        def comment_view(c):
            return (c.get("id"), c.get("user", {}).get("login"), c.get("body"),
                    c.get("created_at"), c.get("updated_at"))

        def review_view(r):
            return (r.get("id"), r.get("user", {}).get("login"), r.get("state"), r.get("commit_id"))

        if (current["head"]["sha"] != head or current["body"] != body
                or [x["name"] for x in current["labels"]] != [x["name"] for x in labels]
                or [comment_view(c) for c in current_comments] != [comment_view(c) for c in state["comments"]]
                or [review_view(r) for r in current_reviews] != [review_view(r) for r in state["reviews"]]):
            head, identities, ids = current["head"]["sha"], [], []
            raise ValueError("PR changed during evaluation; rerun")
    except (ValueError, KeyError, TypeError, OSError) as exc:
        rules = [("Evidence", False, f"evidence unavailable: {exc}")]
    summary = render_summary(head, rules, identities, ids)
    Path(summary_path).write_text(summary)
    print(summary)  # The job log carries the summary too; the job's own conclusion is the check.
    passed = all(ok for _, ok, _ in rules)
    return 0 if mode == "warn" or passed else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checks", default="receipts/checks.json")
    parser.add_argument("--mode", choices=("fail", "warn"), default="fail")
    parser.add_argument("--prepare", help="write pre-execution contract identity to this path")
    args = parser.parse_args()
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    number = event.get("pull_request", event.get("issue", {}))["number"]
    client = GitHub(os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"])
    if args.prepare:
        pr = client.request(f"pulls/{number}")
        cid, version, issue = parse_contract_line(pr["body"])
        body = client.request(f"issues/{issue}")["body"]
        Path(args.prepare).write_text(json.dumps({"id": cid, "version": version, "digest": digest(body)}))
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            output.write(f"head={pr['head']['sha']}\n")
        return 0
    try:
        checks = json.loads(Path(args.checks).read_text())
    except OSError:
        checks = None
    except ValueError:
        checks = {}  # Retain a malformed artifact as a receipt parse error, not absent data.
    config = json.loads(Path(__file__).with_name("gate-config.json").read_text())
    session = (f"github:{os.environ['GITHUB_RUN_ID']}:{os.environ['GITHUB_RUN_ATTEMPT']}:checks"
               if "GITHUB_RUN_ID" in os.environ else None)
    return publish(client, number, checks, config, args.mode, os.environ["GITHUB_STEP_SUMMARY"], session)


if __name__ == "__main__":
    raise SystemExit(main())
