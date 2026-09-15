import copy
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from gate import receipt_from_junit
from gate.evaluate import (
    GitHub,
    checks_failures,
    contract_policy,
    digest,
    evaluate,
    load_state,
    main,
    names_id,
    parse_contract_line,
    parse_receipts,
    publish,
    render_summary,
    validate_receipt,
)
from gate.receipt_from_junit import build_receipt, git_identity, junit_tests, run_commands
from gate.receipt_from_junit import main as receipt_main

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "gate/gate-config.json").read_text())
OWNER = "timhoatson-ship-it"
HEAD = "a" * 40


class StubGitHub:
    """The REST/GraphQL boundary uses only fixture data; every request path is logged by name."""
    def __init__(self, state):
        self.state, self.requested = state, []

    def request(self, path, data=None):
        self.requested.append(path)
        return {"pulls/2": self.state["pr"], "issues/1": self.state["issue"],
                f"git/commits/{self.state['pr']['head']['sha']}": {
                    "tree": {"sha": self.state["tree"]}}}[path]

    def list(self, path):
        key = {"issues/1/comments": "approval_comments", "issues/2/comments": "comments",
               "pulls/2/files": "files", "pulls/2/reviews": "reviews", "issues/2/timeline": "timeline"}[path]
        return self.state[key]

    def body_edits(self, number):
        assert number == 1
        return self.state["body_edits"]


@pytest.fixture
def case():
    state = json.loads((ROOT / "tests/fixtures/happy.json").read_text())
    template = state.pop("receipt")
    # Fixture construction is independent of the gate's normalisation function.
    template["contract"]["digest"] = hashlib.sha256(state["issue"]["body"].rstrip("\n").encode()).hexdigest()
    receipts = {stage: {**copy.deepcopy(template), "stage": stage, **fields}
                for stage, fields in state.pop("stages").items()}
    return state, receipts


def comment(body, author=OWNER):
    return {"user": {"login": author}, "body": body,
            "created_at": "2026-09-08T12:00:00Z", "updated_at": "2026-09-08T12:00:00Z"}


def populated(case):
    state, receipts = copy.deepcopy(case)
    state["comments"] += [comment("```receipt\n" + json.dumps(r) + "\n```")
                          for stage, r in receipts.items() if stage != "checks"]
    return StubGitHub(state), receipts.get("checks")


def results(case):
    client, checks = populated(case)
    return {rule: (ok, reason) for rule, ok, reason in evaluate(load_state(client, 2), checks, CONFIG)}


def outcome(case, index, value):
    tests = case[1]["checks"]["tests"]
    tests["cases"][index]["outcome"] = value
    for key in ("passed", "failed", "skipped"):
        tests[key] = sum(c["outcome"] == key for c in tests["cases"])


def test_g1_all_required_evidence_passes(case):
    rules = results(case)
    assert len(rules) == 8
    assert all(ok for ok, _ in rules.values())
    summary = render_summary(HEAD, [(key, *value) for key, value in rules.items()], case[1].values())
    assert summary.count("| satisfied |") == 8
    assert "agent-reported" in summary and "model_id=unreported" in summary


def test_g2_independent_review_missing(case):
    del case[1]["review"]
    assert results(case)["Stages"] == (False, f"independent review not recorded for {HEAD}")


def test_g3_no_tests_collected(case):
    case[1]["checks"]["tests"] = {"collected": 0, "passed": 0, "failed": 0, "skipped": 0, "cases": []}
    passed, reason = results(case)["Checks"]
    assert not passed and reason.split("; ")[0] == "no tests collected"


@pytest.mark.parametrize("absent", [False, True])
def test_g4_skipped_mandatory_id(case, absent):
    if absent:
        case[1]["checks"]["tests"]["cases"][3]["name"] = "test_unrelated"
        assert results(case)["Checks"] == (False, "mandatory acceptance ID G4 has no dedicated test")
    else:
        outcome(case, 3, "skipped")
        assert results(case)["Checks"] == (False, "mandatory acceptance ID G4 skipped: test_g4_skip")


def test_g4_skipped_dedicated_case_fails_even_if_another_dedicated_case_passed(case, tmp_path):
    # A skipped dedicated case for a mandatory ID must fail the rule even when a sibling
    # dedicated case for the same ID passed: the old rule only checked "any passed" and silently
    # ignored a skipped case as long as another one happened to pass (see G4).
    tests = case[1]["checks"]["tests"]
    tests["cases"].append({"name": "test_g4_extra", "outcome": "skipped"})
    tests["collected"] = len(tests["cases"])
    for key in ("passed", "failed", "skipped"):
        tests[key] = sum(c["outcome"] == key for c in tests["cases"])
    assert results(case)["Checks"] == (False, "mandatory acceptance ID G4 skipped: test_g4_extra")
    client, checks = populated(case)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1
    summary = (tmp_path / "summary").read_text()
    assert "mandatory acceptance ID G4 skipped: test_g4_extra" in summary
    assert "G4 ← test_g4_skip, test_g4_extra (skipped)" in summary


def test_h9_excepted_skipped_dedicated_test_passes(case, tmp_path):
    # H9: skip + matching owner exception passes with the exception named and "(skipped)" shown.
    case[0]["comments"].append(comment("Baseline exception: G4 — known flaky environment"))
    outcome(case, 3, "skipped")
    client, checks = populated(case)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 0
    summary = (tmp_path / "summary").read_text()
    assert ("checks satisfied with baseline exception for G4 "
           "(candidate-authored, not independently observed)") in summary
    assert "G4 ← test_g4_skip (skipped)" in summary


def test_combined_case_alone_satisfies_no_mandatory_id():
    # One testcase naming every mandatory ID is evidence for none of them: each ID needs a case
    # whose name matches it and no other mandatory ID (see S2).
    ids = [f"G{i}" for i in range(1, 14)]
    combined = {"name": "test_" + "_".join(key.lower() for key in ids), "outcome": "passed"}
    tests = {"collected": 1, "passed": 1, "failed": 0, "skipped": 0, "cases": [combined]}
    receipt = {"setup_exit_status": 0, "lint_exit_status": 0, "exit_status": 0, "tests": tests}
    failures, excused = checks_failures(receipt, ids, {})
    assert not excused
    assert failures == [f"mandatory acceptance ID {key} has no dedicated test" for key in ids]


def test_dedicated_test_per_id_alongside_combined_case_satisfies_rule():
    ids = [f"G{i}" for i in range(1, 14)]
    combined = {"name": "test_" + "_".join(key.lower() for key in ids), "outcome": "passed"}
    dedicated = [{"name": f"test_{key.lower()}_example", "outcome": "passed"} for key in ids]
    cases = [combined] + dedicated
    tests = {"collected": len(cases), "passed": len(cases), "failed": 0, "skipped": 0, "cases": cases}
    receipt = {"setup_exit_status": 0, "lint_exit_status": 0, "exit_status": 0, "tests": tests}
    failures, excused = checks_failures(receipt, ids, {})
    assert not failures and not excused


def test_gate_own_suite_satisfies_mandatory_ids_from_fixture():
    # The gate's own G1-G13 tests are already named one-per-ID (see fixture cases); the repo's
    # own checks receipt must satisfy the new dedicated-test rule with no exceptions needed.
    fixture = json.loads((ROOT / "tests/fixtures/happy.json").read_text())
    ids = [f"G{i}" for i in range(1, 14)]
    receipt = {**fixture["receipt"], **fixture["stages"]["checks"]}
    failures, excused = checks_failures(receipt, ids, {})
    assert not failures and not excused


@pytest.mark.parametrize("field,value,reason", [("lint_exit_status", 1, "lint failed"),
                         ("exit_status", 2, "test job did not run to completion"),
                         ("exit_status", 1, "test job did not run to completion"),
                         ("setup_exit_status", 1, "setup failed")])
def test_g5_failed_or_incomplete_check(case, field, value, reason):
    case[1]["checks"][field] = value
    assert results(case)["Checks"] == (False, reason)


@pytest.mark.parametrize("field,value", [("commit", "c" * 40), ("tree", "c" * 40), ("dirty", True)])
def test_g6_stale_receipts(case, field, value):
    case[1]["review"][field] = value
    assert results(case)["Stages"] == (
        False, f"independent review not recorded for {HEAD}: evidence stale")


@pytest.mark.parametrize("field,value", [("version", "2"), ("digest", "0" * 64), ("id", "CHG-123")])
def test_g7_contract_mismatch(case, field, value):
    case[1]["review"]["contract"][field] = value
    assert results(case)["Contract"] == (False, "contract mismatch")


@pytest.mark.parametrize("stage", ["review", "adversarial"])
def test_g8_unresolved_blocker(case, stage):
    case[1][stage]["findings"] = [{"id": "F1", "severity": "Blocker", "resolved": False}]
    assert results(case)["Review"] == (False, f"{stage} finding F1 is an unresolved Blocker")
    case[1][stage]["findings"][0]["resolved"] = True
    assert results(case)["Review"][0]


@pytest.mark.parametrize("path", [".github/workflows/gate.yml", ".github/workflows/delivery-gate.yml",
                         "gate/gate-config.json", ".github/CODEOWNERS", "AGENTS.md", "CLAUDE.md", "PROJECT.md",
                         ".claude/agents/reviewer.md", ".claude/settings.json", ".claude-plugin/plugin.json"])
def test_g9_protected_paths_need_owner(case, path):
    state = case[0]
    state["files"] = [{"filename": path}]
    assert results(case)["Protection"] == (
        False, f"protected path changed without owner approval: {path}")
    state["pr"]["labels"] = [{"name": "gate-change-approved"}]
    assert not results(case)["Protection"][0]  # A label without a timeline event is insufficient.
    state["timeline"] = [{"event": "labeled", "label": {"name": "gate-change-approved"},
                          "actor": {"login": "stranger"}}]
    assert not results(case)["Protection"][0]
    state["timeline"][0]["actor"]["login"] = OWNER
    assert results(case)["Protection"][0]
    state["pr"]["labels"] = []
    state["reviews"] = [{"user": {"login": OWNER}, "state": "APPROVED", "commit_id": HEAD}]
    assert results(case)["Protection"][0]
    state["reviews"][0]["commit_id"] = "c" * 40
    assert not results(case)["Protection"][0]


@pytest.mark.parametrize("path", ["doctrine/CLAUDE.md", "tests/CLAUDE.md", ".mcp.json", "pyproject.toml",
                         "requirements-dev.txt", "AGENTS.md ", "AGENTS.md.", "İnstall/AGENTS.md",
                         "AGENTS.override.md", "tests/AGENTS.override.md",
                         "AGENTS.md\t",  # R3: trailing tab stripped like a trailing space or dot.
                         "templates/pr-report.md", "vendor/CODEOWNERS",  # R3: templates/**, **/codeowners.
                         ".ruff.toml", "conftest.py", "tests/conftest.py", "pytest.ini",
                         "CLAUDE.local.md",  # R7: check-configuration override files.
                         "tests/ruff.toml", "CODEOWNERS",  # S2a: nested ruff config; root CODEOWNERS.
                         "tests/.ruff.toml", "tests/pyproject.toml",  # S2a: nested ruff/pyproject.
                         ".pytest.ini", "tests/.pytest.ini", "tests/pytest.ini", "tests/tox.ini",
                         "tests/setup.cfg", ".ignore", "tests/.ignore"])  # S3: cheap-to-protect names.
def test_h4_protected_paths_normalised(case, path):
    # H4: paths missed in CHG-000, plus Unicode/trailing-character edge cases; patterns stay
    # lower-case by convention (only the candidate path side is normalised).
    assert all(p == p.lower() for p in CONFIG["protected_paths"])
    case[0]["files"] = [{"filename": path}]
    assert results(case)["Protection"] == (
        False, f"protected path changed without owner approval: {path}")


@pytest.mark.parametrize("path,protected", [("README.md", False), ("gate//evaluate.py", True)])
def test_protected_path_matching_double_slash_and_unprotected_path(case, path, protected):
    # R3: a negative case (README.md is not protected) alongside a double-slash path that must
    # still normalise and match gate/** (gate//evaluate.py).
    case[0]["files"] = [{"filename": path}]
    ok, reason = results(case)["Protection"]
    assert ok == (not protected)
    if protected:
        assert path in reason


@pytest.mark.parametrize("stage", ["checks", "review", "verify", "adversarial"])
def test_g10_provider_unavailable(case, stage):
    case[1][stage]["status"] = "unavailable"
    assert results(case)["Fallbacks"] == (
        False, f"{stage} provider unavailable; absence is not a pass")


def test_g11_second_evaluation_publishes_nothing_for_the_old_head(case, tmp_path):
    old = copy.deepcopy(case)
    del old[1]["review"]
    client, checks = populated(old)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "old.md") == 1
    old_summary = (tmp_path / "old.md").read_text()
    assert f"Candidate: `{HEAD}`" in old_summary
    new_head = "c" * 40
    case[0]["pr"]["head"]["sha"] = new_head
    for receipt in case[1].values():
        receipt["commit"] = new_head
    new_client, new_checks = populated(case)
    client.state = new_client.state
    assert publish(client, 2, new_checks, CONFIG, "fail", tmp_path / "new.md") == 0
    new_summary = (tmp_path / "new.md").read_text()
    assert f"Candidate: `{new_head}`" in new_summary
    assert HEAD not in new_summary  # Nothing from the old head's evaluation leaks into this one.
    for i, c in enumerate(new_checks["tests"]["cases"], 1):
        assert f"G{i} ← {c['name']}" in new_summary
    assert "check-runs" not in client.requested  # No check run is ever created by the gate.


def test_h1_success_verdict_without_check_run(case, tmp_path):
    # H1: a fully-satisfied PR passes on the evaluate job's own conclusion; the gate never
    # publishes a check run named delivery-gate through the Checks API.
    client, checks = populated(case)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 0
    assert "check-runs" not in client.requested


def test_h2_failure_verdict_names_rule(case, tmp_path):
    # H2: any failed rule concludes the job as failure and names the rule/reason in the summary.
    del case[1]["review"]
    client, checks = populated(case)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1
    assert f"independent review not recorded for {HEAD}" in (tmp_path / "summary").read_text()


def test_g12_exception_excuses_only_named_id_and_is_visible(case):
    text = "Baseline exception: G4 — pre-existing environment failure"
    case[0]["comments"].append(comment(text))
    assert results(case)["Checks"] == (True, ("lint and tests ran; exit statuses and report as "
                                       "produced by the candidate's own commands "
                                       "(candidate-authored, not independently observed)"))
    outcome(case, 3, "failed")
    case[1]["checks"]["exit_status"] = 1
    case[1]["verify"]["results"][3]["result"] = "FAIL"
    rules = results(case)
    assert all(ok for ok, _ in rules.values())
    assert rules["Checks"] == (True, ("checks satisfied with baseline exception for G4 "
                               "(candidate-authored, not independently observed)"))
    assert text in render_summary(HEAD, [(key, *value) for key, value in rules.items()])
    case[0]["comments"].append(comment("Baseline exception: lint — pre-existing lint failure"))
    case[1]["checks"]["lint_exit_status"] = 1
    assert results(case)["Checks"] == (True, ("checks satisfied with baseline exception for G4, "
                                       "LINT (candidate-authored, not independently observed)"))
    outcome(case, 4, "failed")
    assert not results(case)["Checks"][0]


@pytest.mark.parametrize("result,category", [("NOT_VERIFIED", "observed"), ("FAIL", "observed"),
                                           ("PASS", "judged"), ("ABSENT", "observed")])
def test_g13_required_example_not_verified(case, result, category):
    if result == "ABSENT":
        case[1]["verify"]["results"].pop()
    else:
        case[1]["verify"]["results"][12].update(result=result, category=category)
    assert results(case)["Verify"] == (False, "verification G13 is not PASS with category observed")


@pytest.mark.parametrize("body,message", [
    ("", "contract reference missing or malformed"),
    ("Contract: CHG-000 v1 (#1) extra", "contract reference missing or malformed"),
    ("Contract: CHG-000 v1 #1", "contract reference missing or malformed"),
    ("Contract: CHG-000 v1 (#1)\nContract: CHG-000 v1 (#1)",  # H7: two well-formed candidates.
     "contract reference ambiguous: 2 candidate lines")])
def test_contract_line_rejects_malformed_or_ambiguous_references(body, message):
    with pytest.raises(ValueError, match=message):
        parse_contract_line(body)


def test_h5_format_example_in_fence_is_not_a_candidate():
    # H5: a fenced format example doesn't fully match the pattern, so isn't a second candidate.
    body = "Contract: CHG-001 v1 (#4)\n```\nContract: CHG-<n> v<version> (#<issue>)\n```"
    assert parse_contract_line(body) == ("CHG-001", "1", 4)


@pytest.mark.parametrize("body", [
    *(f"Intro\n<{tag}>\nContract: CHG-000 v1 (#1)\n</{tag}>\nMore text"
      for tag in ("details", "script", "style")),
    # R8: a decoy closer sitting inside a (removed) HTML comment must not end the block early.
    *(f"Intro\n<{tag}>\n<!-- </{tag}> -->\nContract: CHG-001 v1 (#4)\n</{tag}>\nMore"
      for tag in ("details", "script", "style", "DeTaIls")),
    # R8: a nested block of the same tag must not end the outer block at its own closer.
    *(f"Intro\n<{tag}><{tag}></{tag}>\nContract: CHG-001 v1 (#4)\n</{tag}>\nMore"
      for tag in ("details", "script", "style")),
    # S2b/S2i/S4: an opener split across lines is still a real opener, whether or not it carries
    # an attribute — the per-line scan used to miss this because the tag could never be matched
    # within a single line.
    "Intro\n<details\n>\nContract: CHG-001 v1 (#4)\n</details>\nMore",
    "Intro\n<details\n open>\nContract: CHG-001 v1 (#4)\n</details>\nMore",
    'Intro\n<details\n class="x">\nContract: CHG-001 v1 (#4)\n</details>\nMore',
    # S2b: a decoy closer for an outer tag placed inside an open <script>/<style> region is not
    # real; the outer <details> never closes, so the contract line stays hidden to the end.
    *(f"Intro\n<details>\n<{tag}>\n</details>\n</{tag}>\nContract: CHG-001 v1 (#4)\nMore"
      for tag in ("script", "style")),
    # T1: a contract line inside a multi-line start tag was wrongly visible because the old code
    # recorded the hiding transition at match.end() (after the tag's own closing '>'), not at the
    # line where the tag opens.
    "Intro\n<script\nContract: CHG-001 v1 (#4)\n>\n</script>",
    "Intro\n<details\nContract: CHG-001 v1 (#4)\n>\nBody\n</details>",
    # T1: an opener with no closing '>' anywhere in the body never matched TAG_EVENT at all and
    # hides nothing; GitHub still treats it as an open, unterminated tag to the end of the body.
    "Intro\n<details\nContract: CHG-001 v1 (#4)",
])
def test_h6_hidden_elements_are_invisible(body):
    # H6: these hide their contents from GitHub's rendering, like a fence or an HTML comment.
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


def test_h6_sibling_details_blocks_still_parse():
    # R8: a legitimate body with two sibling <details> blocks either side of the visible line.
    body = "<details>a</details>\nContract: CHG-001 v1 (#4)\n<details>b</details>"
    assert parse_contract_line(body) == ("CHG-001", "1", 4)


@pytest.mark.parametrize("body", [
    # The contract line precedes the closer and remains inside the details block.
    "Intro\n<details>\nContract: CHG-001 v1 (#4)\n    </details>\nMore",
])
def test_h6b_closer_rendered_as_literal_text_does_not_close_the_block(body):
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


def test_contract_line_hidden_in_html_comment_is_invisible():
    # The rendered PR body never shows the contents of an HTML comment; a contract line inside
    # one must not satisfy the reference (see S3).
    body = "Intro\n<!--\nContract: CHG-000 v1 (#1)\n-->\nMore text"
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


def test_contract_line_hidden_in_fenced_code_block_is_invisible():
    body = "Intro\n```\nContract: CHG-000 v1 (#1)\n```\nMore text"
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


def test_comment_removal_does_not_let_tag_fragments_reassemble():
    # S4: removing `<!-- x -->` outright let `</det<!-- x -->ails>` rejoin into a genuine-looking
    # `</details>` closer, wrongly ending an open block early and exposing what should stay
    # hidden; replacing the comment with a single space breaks the reassembly.
    body = ("Intro\n<details>\n<!-- hidden -->\n</det<!-- x -->ails>\n"
           "Contract: CHG-001 v1 (#4)\nMore")
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


def test_crlf_fenced_contract_line_is_still_hidden():
    # S4: `FENCE`'s closing `$` anchors before `\n`, not before `\r\n`, so a CRLF body's fence
    # previously never closed and its only contract line leaked through as visible.
    body = "Intro\r\n```\r\nContract: CHG-000 v1 (#1)\r\n```\r\nMore text\r\n"
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


def test_contract_line_hidden_in_tilde_fenced_code_block_is_invisible():
    body = "Intro\n~~~\nContract: CHG-000 v1 (#1)\n~~~\nMore text"
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


@pytest.mark.parametrize("body", [
    # Preserve the CRLF fence and unclosed-comment cases covered before cycle 3.
    "Intro\r\n```\r\nContract: CHG-000 v1 (#1)\r\n```\r\nMore text\r\n",
    # Pin parse_contract_line's lone-CR normalisation.
    "Intro\r```\rContract: CHG-000 v1 (#1)\r```\rMore text\r",
    "Intro\n<!--\nContract: CHG-000 v1 (#1)\nMore text",
])
def test_h6c_crlf_and_lone_cr_fences_and_unclosed_comment_fail_closed(body):
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


def test_h6d_tag_mention_in_a_code_span_before_the_line_is_a_documented_over_rejection():
    # GATE_DESIGN.md records this code-span tag mention as a fail-closed over-rejection.
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line("Uses `<details>` for docs.\nContract: CHG-001 v1 (#4)")


def test_contract_line_hidden_in_unterminated_comment_is_invisible():
    # GitHub renders nothing after an unterminated `<!--`: the old `(?s)<!--.*?-->` strip
    # requires a closing `-->` and leaves an unterminated comment's contents untouched, so a
    # line hidden inside one was wrongly treated as visible.
    body = "Intro\n<!--\nContract: CHG-000 v1 (#1)\nMore text"
    with pytest.raises(ValueError, match="contract reference missing or malformed"):
        parse_contract_line(body)


def test_contract_line_visible_in_multiline_inline_span_is_not_stripped_as_a_fence():
    # A ``` that does not start a line is not a fence GitHub renders as code; the old
    # non-line-anchored `(?s)```.*?```` regex stripped it anyway, hiding a genuinely visible line.
    body = "See ```context\nContract: CHG-000 v1 (#1)\nmore``` text"
    assert parse_contract_line(body) == ("CHG-000", "1", 1)


def test_contract_line_span_plus_unterminated_comment_fails_closed():
    # Combines both defects: a visible line sits inside a non-fence ``` span (wrongly stripped
    # by the old code) while a decoy line sits inside an unterminated comment (wrongly left
    # visible by the old code). Both are well-formed raw candidates (H7), so the fixed parser
    # fails closed as ambiguous rather than picking either line.
    body = ("See ```context\nContract: CHG-000 v1 (#1)\nmore``` text\n"
           "<!--\nContract: CHG-111 v2 (#2)\nMore text")
    with pytest.raises(ValueError, match="contract reference ambiguous: 2 candidate lines"):
        parse_contract_line(body)


def test_h7_two_candidates_are_ambiguous():
    # A visible line accompanied by a well-formed decoy inside a real fence (H7) is ambiguous and
    # fails closed, rather than being accepted by ignoring the decoy. The single-line HTML
    # comment decoy never counts: its whole line does not fully match the reference pattern.
    body = ("<!-- Contract: CHG-999 v9 (#9) -->\nContract: CHG-000 v1 (#1)\n"
           "```\nContract: CHG-888 v8 (#8)\n```")
    with pytest.raises(ValueError, match="contract reference ambiguous: 2 candidate lines"):
        parse_contract_line(body)


def test_contract_parser_and_digest():
    assert parse_contract_line("Description\nContract: CHG-123 v2 (#456)") == ("CHG-123", "2", 456)
    expected = hashlib.sha256(b"line 1\nline 2 ").hexdigest()
    assert digest("line 1\r\nline 2 \r\n\r\n") == expected
    assert digest("line 1\nline 2") != expected
    body = (ROOT / "gate/CHG-000-completion-gate-v0.md").read_text().split("\n---\n", 1)[1].lstrip("\n")
    assert contract_policy(body, CONFIG) == ([f"G{i}" for i in range(1, 14)],
                                            ["checks", "review", "verify", "adversarial"])
    assert digest(body) == "7f874fab50198d2eff49931f8c5ba50219ea7c5ae23d270c9650996b46354fe5"


@pytest.mark.parametrize("old,new", [("Version: 1", "Version: 2"),
                                   ("Contract ID: CHG-000", "Contract ID: CHG-001")])
def test_contract_header_mismatch(case, old, new):
    case[0]["issue"]["body"] = case[0]["issue"]["body"].replace(old, new)
    for receipt in case[1].values():
        receipt["contract"]["digest"] = digest(case[0]["issue"]["body"])
    assert results(case)["Contract"] == (False, "contract mismatch")


def test_h3_workflow_permissions_have_no_checks_write():
    workflow = (ROOT / ".github/workflows/gate.yml").read_text()
    assert "      mode:" not in workflow and "inputs.mode" not in workflow
    assert "GATE_MODE" not in workflow
    assert "python -I gate/evaluate.py --mode fail" in workflow
    assert re.findall(r"--mode \S+", workflow) == ["--mode fail"]  # R2: the only mode string.
    assert "artifact_id: ${{ steps.upload.outputs.artifact-id }}" in workflow
    assert "artifact-ids: ${{ needs.checks.outputs.artifact_id }}" in workflow
    assert "if: needs.checks.outputs.artifact_id != ''" in workflow and "merge-multiple: true" in workflow
    assert "checks: write" not in workflow  # H3: neither job in the reusable workflow needs it.
    evaluate_perms = re.search(r"(?m)^  evaluate:\n(?:.*\n)*?    permissions:\n((?:      [^\n]+\n)+)",
                               workflow)
    assert evaluate_perms and {line.split(":")[0].strip() for line in evaluate_perms[1].splitlines()} == {
        "contents", "pull-requests", "issues"}
    caller = (ROOT / ".github/workflows/delivery-gate.yml").read_text()
    assert "checks: write" not in caller  # H3: nor does the caller's permissions block.
    assert "issue_comment" not in caller  # R1: a comment-triggered run cannot refresh the PR head's check.
    for event, required in (("pull_request", {"edited"}), ("pull_request_review", {"dismissed"})):
        types = re.search(rf"(?m)^  {event}:\n    types: \[([^\]\n]+)\]$", caller)
        assert types and required <= {t.strip() for t in types[1].split(",")}
    assert re.search(r"(?m)^    concurrency:\n(?:      [^\n]+\n)*      cancel-in-progress: false$", caller)
    # S1: a superseded run cannot overwrite a newer verdict (GitHub judges the newest check
    # suite), so cancelling it only raced the checks job's "Set up job" step; the group is kept
    # (queue runs on one PR in order) but no longer cancels the run in progress.
    assert "|| github.event.issue.number" not in caller  # S2g: dead expression (no issue trigger).
    assert re.search(rf"(?m)^    uses: {OWNER}/agentika-method/\.github/workflows/gate\.yml@[0-9a-f]{{40}}$", caller)
    owners = (ROOT / ".github/CODEOWNERS").read_text().splitlines()
    assert any(line.startswith("#") and "**" in line for line in owners)  # I2: the middle-glob note.
    owner_rules = [line for line in owners if line.startswith("/")]
    assert owner_rules == [f"/{path} @{OWNER}" for path in (".github/", "gate/", "AGENTS.md",
                                                     "AGENTS.override.md", "CLAUDE.md",
                                                     "PROJECT.md", ".claude/", ".claude/agents/",
                                                     ".claude-plugin/", "install/", "agents/",
                                                     "commands/", ".github/CODEOWNERS", ".mcp.json",
                                                     "pyproject.toml", "requirements-dev.txt",
                                                     "templates/", ".ruff.toml", "ruff.toml", "pytest.ini",
                                                     "setup.cfg", "tox.ini", "conftest.py", "CLAUDE.local.md",
                                                     ".pytest.ini", ".ignore")]  # S3: cheap-to-protect names.
    # S3: nested check-configuration files are routed for review too, via CODEOWNERS' own "**".
    nested_rules = [line for line in owners if line.startswith("**/")]
    assert nested_rules == [f"**/{path} @{OWNER}" for path in ("ruff.toml", ".ruff.toml", "pyproject.toml",
                                                     "pytest.ini", ".pytest.ini", "tox.ini", "setup.cfg",
                                                     "conftest.py", "CLAUDE.local.md", ".ignore")]


def test_protected_instruction_sources_match_shipped_copies():
    # AGENTS.md, CLAUDE.md and .claude/agents/** are protected, but their shipped sources under
    # install/ and agents/ are not the file the gate matches: those sources must stay protected
    # and byte-identical to what they install, or a candidate could smuggle a divergent source
    # past review (see Q3).
    for source, shipped in (("install/AGENTS.md", "AGENTS.md"), ("install/CLAUDE.md", "CLAUDE.md"),
                            ("agents/verifier.md", ".claude/agents/verifier.md")):
        assert (ROOT / source).read_bytes() == (ROOT / shipped).read_bytes()
    assert "install/**" in CONFIG["protected_paths"] and "agents/**" in CONFIG["protected_paths"]


@pytest.mark.parametrize("author,key", [("stranger", "G4"), (OWNER, "G5"), (OWNER, "G4")])
def test_baseline_exception_needs_owner_and_matching_id(case, author, key):
    case[0]["comments"].append(comment(f"Baseline exception: {key} – known baseline", author))
    outcome(case, 3, "failed")
    case[1]["checks"]["exit_status"] = 1
    assert results(case)["Checks"] == ((True, ("checks satisfied with baseline exception for G4 "
        "(candidate-authored, not independently observed)"))
        if author == OWNER and key == "G4" else (False,
        "tests failed: test_g4_skip; mandatory acceptance ID G4 has no dedicated test"))


def test_contract_edit_after_approval_and_unapproved(case):
    case[0]["body_edits"].append("2026-09-08T11:01:00Z")
    assert results(case)["Contract"] == (False, "contract mismatch (edited after approval)")
    case[0]["approval_comments"][0]["user"]["login"] = "stranger"
    assert results(case)["Contract"] == (False, "contract not approved by owner")


@pytest.mark.parametrize("field,value", [("dirty", "false"), ("exit_status", False),
        ("started", "yesterday"), ("ended", "2026-09-08T11:00:00Z"), ("session_id", ""),
        ("model_id", None), ("findings", [{"id": "F1", "severity": "Blocker", "resolved": "false"}])])
def test_malformed_receipt_makes_stage_missing(case, field, value):
    case[1]["review"][field] = value
    passed, reason = results(case)["Stages"]
    assert not passed and "independent review not recorded" in reason and "parse error" in reason


def test_wrong_author_bad_json_and_comment_checks_cannot_supply_evidence(case):
    client, checks = populated(case)
    comments = client.state["comments"]
    comments[0]["user"]["login"] = "stranger"
    comments += [comment("```receipt\n{broken\n```"),
                 comment("```receipt\n" + json.dumps(checks) + "\n```")]
    groups, errors = parse_receipts(comments, None, [OWNER], HEAD, case[0]["tree"])
    assert not groups["checks"] and not groups["review"]
    assert "receipt parse error" in errors["unknown"][0]


def test_old_receipt_does_not_replace_current(case):
    old = copy.deepcopy(case[1]["review"])
    old["commit"] = "c" * 40
    case[0]["comments"].append(comment("```receipt\n" + json.dumps(old) + "\n```"))
    assert all(ok for ok, _ in results(case).values())


@pytest.mark.parametrize("name,expected", [("test_g4_skipped_mandatory", True), ("test_G4", True),
                                         ("test_g40", False), ("test_ag4", False)])
def test_acceptance_id_whole_token(name, expected):
    assert names_id(name, "G4") == expected


def test_contract_sections_and_risk(case):
    body = case[0]["issue"]["body"].replace("G13", "ABC123") + "\n## 8. Notes\n| X99 | optional |\n"
    ids, stages = contract_policy(body, CONFIG)
    assert "ABC123" in ids and "X99" not in ids and "adversarial" in stages
    with pytest.raises(ValueError, match="risk missing"):
        contract_policy(body.replace("Risk: High", "Risk: Unknown"), CONFIG)


def test_rename_and_label_reapplication_need_owner(case):
    state = case[0]
    state["files"] = [{"filename": "ordinary.txt", "previous_filename": "gate/evaluate.py"}]
    state["pr"]["labels"] = [{"name": "gate-change-approved"}]
    state["timeline"] = [{"event": event, "label": {"name": "gate-change-approved"},
                          "actor": {"login": author}} for event, author in
                         [("labeled", OWNER), ("unlabeled", OWNER), ("labeled", "stranger")]]
    assert results(case)["Protection"] == (
        False, "protected path changed without owner approval: gate/evaluate.py")


@pytest.mark.parametrize("path", ["Agents/reviewer.md", "AGENTS.MD", ".Claude/settings.json"])
def test_g9_protected_path_matching_is_case_insensitive(case, path):
    # `fnmatchcase` is case-sensitive; on a case-insensitive filesystem (the owner's own machine,
    # where subagent sessions run) a PR adding e.g. `Agents/reviewer.md` overwrites the protected
    # `agents/reviewer.md` on checkout without tripping this rule unless both the changed path and
    # the configured pattern are casefolded before matching (see T4).
    state = case[0]
    state["files"] = [{"filename": path}]
    assert not results(case)["Protection"][0]


@pytest.mark.parametrize("mode,exit_status", [("fail", 1), ("warn", 0)])
def test_missing_artifact_fails_and_warn_exits_zero_but_records_failure(case, tmp_path, mode, exit_status):
    client, _ = populated(case)
    assert publish(client, 2, None, CONFIG, mode, tmp_path / "summary") == exit_status
    summary = (tmp_path / "summary").read_text()
    assert "checks not recorded" in summary  # S2d: a neutral exit still records the failed rule.


def test_rest_and_graphql_pagination():
    class Pages(GitHub):
        def request(self, path, data=None):
            if path != "/graphql":
                return list(range(100)) if path.endswith("&page=1") else [100]
            first = data["variables"]["cursor"] is None
            return {"data": {"repository": {"issue": {"lastEditedAt": None, "userContentEdits": {
                "nodes": [{"editedAt": "first" if first else "second"}],
                "pageInfo": {"hasNextPage": first, "endCursor": "cursor"}}}}}}
    client = Pages("owner/repo", "unused")
    assert client.list("issues/1/comments") == list(range(101))
    assert client.body_edits(1) == ["first", "second"]


def test_junit_counts_names_and_receipt(tmp_path, case):
    path = tmp_path / "junit.xml"
    path.write_text('<testsuites><testsuite tests="4"><testcase name="test_g1"/>'
                    '<testcase name="test_g4"><skipped/></testcase><testsuite>'
                    '<testcase name="test_g5"><failure/></testcase>'
                    '<testcase name="test_g13"><error/></testcase></testsuite></testsuite></testsuites>')
    tests = junit_tests(path)
    assert (tests["collected"], tests["passed"], tests["failed"], tests["skipped"]) == (4, 1, 2, 1)
    identity = {key: case[1]["checks"][key] for key in ("commit", "tree", "dirty")}
    receipt = build_receipt(path, identity, case[1]["checks"]["contract"], {"tests": "pytest"},
                            {"setup": 0, "lint": 0, "tests": 1},
                            "2026-09-08T12:00:00Z", "2026-09-08T12:01:00Z", "test-session")
    assert validate_receipt(receipt)["tests"]["cases"][1]["name"] == "test_g4"


@pytest.mark.parametrize("xml", ["<broken", "<html/>", "<testsuite><testcase/></testsuite>"])
def test_bad_junit_never_passes(tmp_path, case, xml):
    path = tmp_path / "junit.xml"
    path.write_text(xml)
    receipt = build_receipt(path, {}, {}, {}, {"setup": 0, "lint": 0, "tests": 0}, "", "", "")
    assert receipt["tests"]["collected"] == 0 and receipt["report_error"]


def test_git_clean_tree_binding(tmp_path):
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, capture_output=True)
    git("init")
    git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
        "commit", "--allow-empty", "-m", "isolated fixture")
    identity = git_identity(tmp_path)
    assert len(identity["commit"]) == 40 and len(identity["tree"]) == 40 and not identity["dirty"]
    (tmp_path / "reports").mkdir()
    assert git_identity(tmp_path) == identity
    (tmp_path / "uncommitted").write_text("change")
    assert git_identity(tmp_path) == {**identity, "dirty": True}


def test_command_capture_continues_after_failures_without_host_token(tmp_path, monkeypatch):
    calls = []
    candidate, logs = tmp_path / "candidate", tmp_path / "logs"
    candidate.mkdir()
    def start(command, **kwargs):
        assert (candidate / "reports").is_dir() and (logs / "reports").is_dir()
        assert f"{candidate}:/work:ro" in command and f"{logs / 'reports'}:/work/reports" in command
        return "container-id\n"
    monkeypatch.setattr("subprocess.check_output", start)
    def run(command, **kwargs):
        calls.append(command)
        return type("Result", (), {"returncode": 1 if command[-1] == "lint" else 0})()
    monkeypatch.setattr("subprocess.run", run)
    assert run_commands(candidate, {"setup": "install", "lint": "lint", "tests": "pytest"},
                        logs) == {"setup": 0, "lint": 1, "tests": 0}
    assert calls[2] == ["docker", "exec", "container-id", "sh", "-c", "pytest"]
    assert all("GITHUB_TOKEN" not in command for command in calls)
    # The empty mountpoint must not survive the run, or a second run against the same checkout
    # fails closed with "reports path exists in candidate" (see Q5).
    assert not (candidate / "reports").exists()


@pytest.mark.skipif(not shutil.which("docker") or subprocess.run(
    ["docker", "info"], capture_output=True, check=False).returncode != 0, reason="Docker engine unavailable")
def test_real_docker_reports_mount(tmp_path):
    candidate, logs = tmp_path / "candidate", tmp_path / "logs"
    candidate.mkdir()
    assert run_commands(candidate, {"tests": "echo ok > /work/reports/junit.xml"}, logs) == {"tests": 0}
    assert (logs / "reports/junit.xml").read_text() == "ok\n"
    assert (logs / "reports").stat().st_mode & 0o777 == 0o777  # Mode required before docker run.


@pytest.mark.parametrize("field,value", [("dirty", True), ("tree", "c" * 40), ("session_id", "")])
def test_current_bad_receipt_cannot_hide_behind_good_one(case, field, value):
    bad = copy.deepcopy(case[1]["review"])
    bad[field] = value
    case[0]["comments"].append(comment("```receipt\n" + json.dumps(bad) + "\n```"))
    assert not results(case)["Stages"][0]


def test_exception_does_not_excuse_other_id_in_same_test(case):
    case[0]["comments"].append(comment("Baseline exception: G4 - known baseline"))
    case[1]["checks"]["tests"]["cases"][3]["name"] = "test_g4_g5_combined"
    outcome(case, 3, "failed")
    case[1]["checks"]["exit_status"] = 1
    assert results(case)["Checks"] == (False, "tests failed: test_g4_g5_combined")


@pytest.mark.parametrize("field", ["head", "body", "labels", "comments", "reviews"])
def test_pr_race_fails_on_current_head(case, tmp_path, field):
    client, checks = populated(case)
    request, calls = client.request, []
    def racing_request(path, data=None):
        if path == "pulls/2":
            calls.append(path)
            if len(calls) == 2 and field in ("head", "body", "labels"):
                if field == "head":
                    client.state["pr"]["head"] = {"sha": "c" * 40}
                elif field == "body":
                    client.state["pr"]["body"] = "edited body"
                else:
                    client.state["pr"]["labels"] = [{"name": "late-arrival"}]
        return request(path, data)
    client.request = racing_request
    listed, list_calls = client.list, []
    def racing_list(path):
        if field == "comments" and path == "issues/2/comments":
            list_calls.append(path)
            if len(list_calls) == 2:
                # Reassign rather than mutate in place, so the state["comments"] list load_state
                # already captured stays the pre-race snapshot.
                client.state["comments"] = client.state["comments"] + [comment("late arrival")]
        elif field == "reviews" and path == "pulls/2/reviews":
            list_calls.append(path)
            if len(list_calls) == 2:
                client.state["reviews"] = client.state["reviews"] + [
                    {"id": 999, "user": {"login": OWNER}, "state": "APPROVED", "commit_id": HEAD}]
        return listed(path)
    client.list = racing_list
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1
    current = "c" * 40 if field == "head" else HEAD
    summary = (tmp_path / "summary").read_text()
    assert f"Candidate: `{current}`" in summary
    assert "PR changed during evaluation; rerun" in summary


def test_pr_race_ignores_reaction_only_comment_change(case, tmp_path):
    # A reaction count changes without an updated_at change or any real event; the evaluated
    # projection must not treat that as "PR changed during evaluation" (see Q2).
    client, checks = populated(case)
    listed, list_calls = client.list, []
    def racing_list(path):
        if path == "issues/2/comments":
            list_calls.append(path)
            if len(list_calls) == 2:
                client.state["comments"] = [{**c, "reactions": {"+1": 3}}
                                            for c in client.state["comments"]]
        return listed(path)
    client.list = racing_list
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 0
    assert f"Candidate: `{HEAD}`" in (tmp_path / "summary").read_text()


def test_pr_race_still_fails_on_comment_body_change(case, tmp_path):
    client, checks = populated(case)
    listed, list_calls = client.list, []
    def racing_list(path):
        if path == "issues/2/comments":
            list_calls.append(path)
            if len(list_calls) == 2:
                client.state["comments"] = [{**c, "body": c["body"] + " edited"}
                                            for c in client.state["comments"]]
        return listed(path)
    client.list = racing_list
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1
    assert "PR changed during evaluation; rerun" in (tmp_path / "summary").read_text()


@pytest.mark.parametrize("kind", ["receipt", "approval", "baseline exception"])
@pytest.mark.parametrize("field,value", [("updated_at", "2026-09-08T13:00:00Z"),
                                       ("created_at", None), ("updated_at", None)])
def test_edited_or_undated_comments_are_ignored(case, tmp_path, kind, field, value):
    outcome(case, 3, "failed")
    case[0]["comments"].append(comment("Baseline exception: G4 — known baseline"))
    client, checks = populated(case)
    target = (client.state["approval_comments"][0] if kind == "approval" else
              client.state["comments"][1 if kind == "receipt" else 0])
    target[field] = value
    rule = {"receipt": "Stages", "approval": "Contract", "baseline exception": "Checks"}[kind]
    rules = {r: (ok, reason) for r, ok, reason in evaluate(load_state(client, 2), checks, CONFIG)}
    assert not rules[rule][0]
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1
    if kind == "receipt":
        # An edited or undated receipt comment fails its stage closed, regardless of which
        # timestamp is missing/changed, rather than being silently ignored (see G-P3).
        assert rules[rule] == (False, (f"independent review not recorded for {HEAD}: "
                                      "review receipt comment edited after posting; stage fails closed"))
        assert ("review receipt comment edited after posting; stage fails closed"
                in (tmp_path / "summary").read_text())
    else:
        reason = "edited after posting" if value else "missing timestamps"
        assert f"{kind} comment {reason}; ignored" in (tmp_path / "summary").read_text()


def test_edited_blocker_receipt_does_not_fall_back_to_earlier_valid_receipt(case, tmp_path):
    client, checks = populated(case)
    blocker = copy.deepcopy(case[1]["review"])
    blocker["findings"] = [{"id": "F1", "severity": "Blocker", "resolved": False}]
    later = comment("```receipt\n" + json.dumps(blocker) + "\n```")
    later["updated_at"] = "2026-09-08T13:00:00Z"  # Edited after posting.
    client.state["comments"].append(later)
    rules = {r: (ok, reason) for r, ok, reason in evaluate(load_state(client, 2), checks, CONFIG)}
    assert rules["Stages"] == (False,
        "review: review receipt comment edited after posting; stage fails closed")


def test_edited_receipt_with_rewritten_commit_still_fails_closed(case, tmp_path):
    # An edited comment's body is untrusted, including `commit`: rewriting it away from head
    # must not let the edited receipt escape the fail-closed rule (see G-P3/Q1).
    client, checks = populated(case)
    blocker = copy.deepcopy(case[1]["review"])
    blocker["findings"] = [{"id": "F1", "severity": "Blocker", "resolved": False}]
    blocker["commit"] = "c" * 40
    later = comment("```receipt\n" + json.dumps(blocker) + "\n```")
    later["updated_at"] = "2026-09-08T13:00:00Z"  # Edited after posting.
    client.state["comments"].append(later)
    rules = {r: (ok, reason) for r, ok, reason in evaluate(load_state(client, 2), checks, CONFIG)}
    assert rules["Stages"] == (False,
        "review: review receipt comment edited after posting; stage fails closed")
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1


def test_edited_comment_with_broken_json_fails_all_stages_closed(case, tmp_path):
    # Broken JSON in an edited comment cannot even be inspected for a declared stage, so every
    # receipt-bearing stage must fail closed rather than the receipt being silently dropped.
    client, checks = populated(case)
    later = comment("```receipt\n{not json\n```")
    later["updated_at"] = "2026-09-08T13:00:00Z"  # Edited after posting.
    client.state["comments"].append(later)
    rules = {r: (ok, reason) for r, ok, reason in evaluate(load_state(client, 2), checks, CONFIG)}
    ok, reason = rules["Stages"]
    assert not ok
    for stage in ("review", "verify", "adversarial"):
        assert f"{stage}: receipt comment edited after posting and unparseable; stages fail closed" in reason
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1


def test_h8_edited_checks_receipt_fails_closed(case):
    # H8: an edited comment claiming stage: checks fails closed and is reported, not dropped.
    client, checks = populated(case)
    edited = comment("```receipt\n" + json.dumps({**case[1]["checks"], "stage": "checks"}) + "\n```")
    edited["updated_at"] = "2026-09-08T13:00:00Z"  # Edited after posting.
    client.state["comments"].append(edited)
    rules = {r: (ok, reason) for r, ok, reason in evaluate(load_state(client, 2), checks, CONFIG)}
    assert rules["Stages"] == (
        False, "checks: checks receipt comment edited after posting; stage fails closed")


@pytest.mark.parametrize("push", ["committed", "head_ref_force_pushed"])
@pytest.mark.parametrize("events,approved", [("LP", False), ("PL", True), ("LPUL", True)])
def test_g9_label_must_follow_current_head(case, push, events, approved):
    state = case[0]
    state["files"] = [{"filename": "gate/evaluate.py"}]
    state["pr"]["labels"] = [{"name": "gate-change-approved"}]
    state["timeline"] = [{"event": {"L": "labeled", "U": "unlabeled", "P": push}[e],
                          "label": {"name": "gate-change-approved"}, "actor": {"login": OWNER}}
                         for e in events]
    assert results(case)["Protection"] == (approved, "protected changes approved by owner" if approved
        else "protected path changed without owner approval: gate/evaluate.py (label predates the current head)")


@pytest.mark.parametrize("existing", ["directory", "file", ".", ".git", "missing"])
def test_candidate_reports_path_rejected_without_execution(tmp_path, monkeypatch, case, existing):
    candidate, output = tmp_path / "candidate", tmp_path / "checks.json"
    candidate.mkdir()
    path = candidate / "reports"
    if existing == "directory":
        path.mkdir()
    elif existing == "file":
        path.write_text("candidate output")
    else:
        path.symlink_to(existing)
    monkeypatch.setattr("subprocess.run", lambda *a, **k: pytest.fail("candidate command ran"))
    monkeypatch.setattr("subprocess.check_output", lambda *a, **k: pytest.fail("docker started"))
    monkeypatch.setattr("gate.receipt_from_junit.git_identity", lambda _: {
        key: case[1]["checks"][key] for key in ("commit", "tree", "dirty")})
    contract = tmp_path / "contract.json"
    contract.write_text(json.dumps(case[1]["checks"]["contract"]))
    for key in ("SETUP_COMMAND", "LINT_COMMAND", "TESTS_COMMAND", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"):
        monkeypatch.setenv(key, "stub")
    monkeypatch.setattr("sys.argv", ["receipt_from_junit.py", "--candidate", str(candidate),
        "--contract", str(contract), "--output", str(output), "--logs", str(tmp_path / "logs")])
    receipt_main()
    receipt = json.loads(output.read_text())
    assert receipt["report_error"] == "reports path exists in candidate"
    assert [receipt[k] for k in ("setup_exit_status", "lint_exit_status", "exit_status")] == [125] * 3
    assert validate_receipt(receipt)["tests"]["collected"] == 0


@pytest.mark.parametrize("event", [{"pull_request": {"number": 2, "head": {"sha": "old"}}},
                                   {"issue": {"number": 2, "pull_request": {}}},
                                   {"pull_request": {"number": 2}, "review": {}}])
def test_cli_events_resolve_current_pr_head(case, tmp_path, monkeypatch, event):
    client, checks = populated(case)
    monkeypatch.setattr("gate.evaluate.GitHub", lambda *args: client)
    event_path, checks_path = tmp_path / "event", tmp_path / "checks"
    event_path.write_text(json.dumps(event))
    checks_path.write_text(json.dumps(checks))
    for key, value in {"GITHUB_EVENT_PATH": str(event_path), "GITHUB_REPOSITORY": "owner/repo",
                       "GITHUB_TOKEN": "stub", "GITHUB_STEP_SUMMARY": str(tmp_path / "summary"),
                       "GITHUB_OUTPUT": str(tmp_path / "output")}.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr("sys.argv", ["evaluate.py", "--prepare", str(tmp_path / "contract")])
    assert main() == 0
    assert json.loads((tmp_path / "contract").read_text()) == checks["contract"]
    assert (tmp_path / "output").read_text() == f"head={HEAD}\n"
    monkeypatch.setattr("sys.argv", ["evaluate.py", "--checks", str(checks_path)])
    assert main() == 0
    assert f"Candidate: `{HEAD}`" in (tmp_path / "summary").read_text()


def test_non_regular_junit_is_rejected(tmp_path):
    import os
    path = tmp_path / "junit.xml"
    os.mkfifo(path)
    with pytest.raises(ValueError, match="not a regular file"):
        junit_tests(path)


def test_previous_workflow_attempt_cannot_supply_current_checks(case, tmp_path):
    client, checks = populated(case)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary",
                   expected_session="github:123:2:checks") == 1
    assert "not from this workflow attempt" in (tmp_path / "summary").read_text()


def test_unavailable_api_and_truncated_file_list_fail_closed(case, tmp_path):
    client, checks = populated(case)
    client.state["pr"]["changed_files"] = 2
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1
    assert "PR files incomplete" in (tmp_path / "summary").read_text()
    def unavailable(_):
        raise OSError("API unavailable")
    client.body_edits = unavailable
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 1
    assert "API unavailable" in (tmp_path / "summary").read_text()


@pytest.mark.parametrize("checks", [[], ["not a receipt"], "invalid", {}])
def test_malformed_artifact_is_named_in_failure(case, tmp_path, checks):
    client, _ = populated(case)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary",
                   expected_session="github:123:2:checks") == 1
    assert "receipt parse error" in (tmp_path / "summary").read_text()


def test_publish_prints_the_summary_to_stdout(case, tmp_path, capsys):
    # I1: the job log must carry the summary too, now that nothing is published to the Checks API.
    client, checks = populated(case)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 0
    out = capsys.readouterr().out
    assert f"Candidate: `{HEAD}`" in out
    assert "their honesty is not proven" in out  # T2: the footer names this, pinned by this test.


def test_h10_g_examples_unchanged():
    # H10: G1-G13 from CHG-000, re-executed, still PASS with the same reason strings.
    source = Path(__file__).read_text()
    for i in range(1, 14):
        assert re.search(rf"(?m)^def test_g{i}_", source), f"no dedicated test for G{i}"
    evaluate_source = (ROOT / "gate/evaluate.py").read_text()
    for reason in ("not recorded for", "no tests collected", "evidence stale", "contract mismatch",
                   "is an unresolved Blocker", "protected path changed without owner approval",
                   "provider unavailable; absence is not a pass", "has no dedicated test"):
        assert reason in evaluate_source


@pytest.mark.parametrize("path", sorted((ROOT / "gate").glob("CHG-*.md")), ids=lambda p: p.name)
def test_s2e_every_mandatory_id_has_a_dedicated_test_function(path):
    # S2e: parse each mirror's mandatory IDs the way the gate does, and assert a dedicated
    # test_<id>_ function exists here, so a renamed test fails locally instead of live.
    body = path.read_text().split("\n---\n", 1)[1].lstrip("\n")
    ids, _ = contract_policy(body, CONFIG)
    source = Path(__file__).read_text()
    for key in ids:
        assert re.search(rf"(?m)^def test_{key.lower()}_", source), f"no dedicated test for {key}"


def test_h11_docs_name_the_job_check():
    # H11: docs name the required check as delivery-gate / evaluate, not an API-published run.
    for path in ("gate/GATE_DESIGN.md", "PROJECT.md", "README.md"):
        assert "delivery-gate / evaluate" in (ROOT / path).read_text(), path
    mirror = (ROOT / "gate/CHG-000-completion-gate-v0.md").read_text()
    assert "delivery-gate / evaluate" in mirror and "no longer requested" in mirror
    header, body = mirror.split("\n---\n", 1)
    declared_digest = re.search(r"(?m)^> SHA-256[^\n]*: ([0-9a-f]{64})$", header)
    assert declared_digest and digest(body.lstrip("\n")) == declared_digest[1]
    design = (ROOT / "gate/GATE_DESIGN.md").read_text()
    assert "Re-run all jobs" in design and "cancelled" in design.lower()
    assert "candidate-authored" in design  # T2: the design paragraph is pinned by this test.
    assert "The checks receipt records candidate-authored results; their honesty is not proven." in (
        ROOT / "PROJECT.md").read_text()
    assert receipt_from_junit.__doc__ == (
        "Capture candidate commands outside their container and build a runner-recorded checks receipt.")


def test_h12_evaluate_job_is_the_verdict(case, tmp_path):
    # H12 (live, local proxy): the evaluate job is the verdict, no check-runs request is ever
    # issued, and the caller pins the reusable workflow by a 40-hex SHA.
    workflow = (ROOT / ".github/workflows/gate.yml").read_text()
    assert re.search(r"(?m)^  evaluate:\n", workflow)
    caller = (ROOT / ".github/workflows/delivery-gate.yml").read_text()
    assert re.search(rf"(?m)^    uses: {OWNER}/agentika-method/\.github/workflows/gate\.yml@[0-9a-f]{{40}}$",
                     caller)
    client, checks = populated(case)
    assert publish(client, 2, checks, CONFIG, "fail", tmp_path / "summary") == 0
    assert "check-runs" not in client.requested
