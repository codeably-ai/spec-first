"""Cases for check-account.py: run with `python3 -m unittest discover -s . -p 'test_*.py'` from here."""

import contextlib
import importlib.util
import io
import os
import tempfile
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check-account.py")
_spec = importlib.util.spec_from_file_location("check_account", SCRIPT)
check_account = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_account)

SPEC = ".proj/specs/done/2026-12-25-abcd-thing.yaml"
ACCOUNT = ".proj/runs/2026-12-25-abcd-acceptance.yaml"
DONE = ["the thing exists", "its tests run"]


class CheckAccountTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.write("src/thing.py", "".join("line %d\n" % n for n in range(1, 11)))  # 10 lines
        self.write("tests/test_thing.py", "a\nb\nc\n")
        self.write("vendor/other/docs/x.md", "one\n")
        self.write(".proj/contexts/default/context.yaml",
                   "evidence_roots:\n  other: vendor/other\n  absent: not/here\n")
        self.write(".proj/decisions/2026-12-25-abcd.yaml", "spec: 2026-12-25-abcd\ndecisions: []\n")
        self.write(".proj/specs/planned/next.yaml", "spec: next\n")
        self.write(SPEC, yaml.safe_dump({"spec": "2026-12-25-abcd", "goal": "g", "done": DONE}))

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, relative, content):
        path = os.path.join(self.root, relative)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return path

    def account(self, criteria, plan=SPEC, source=SPEC, path=ACCOUNT):
        self.write(path, yaml.safe_dump({"plan": plan, "criteria_source": source, "criteria": criteria},
                                        sort_keys=False, allow_unicode=True))
        return path

    def met(self, criterion, evidence="src/thing.py:1-10"):
        return {"criterion": criterion, "verdict": "met", "evidence": evidence}

    def run_check(self, path=ACCOUNT):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_account.main(["--repo-root", self.root, os.path.join(self.root, path)])
        return code, out.getvalue() + err.getvalue()

    def assertExit(self, expected, needle=None, path=ACCOUNT):
        code, output = self.run_check(path)
        self.assertEqual(expected, code, output)
        if needle:
            self.assertIn(needle, output)
        return output

    # --- the cases the spec names ----------------------------------------------------------

    def test_CheckAccount_AllMetWithResolvingEvidence_ExitsZero(self):
        self.account([self.met(DONE[0]), self.met(DONE[1], "tests/test_thing.py:1-3; src/thing.py:4")])
        self.assertExit(0, "acceptance account holds")

    def test_CheckAccount_MissingOrRenamedCriterion_ExitsOne(self):
        self.account([self.met(DONE[0])])
        self.assertExit(1, '"its tests run" — not judged')
        self.account([self.met(DONE[0]), self.met("its tests all run")])
        output = self.assertExit(1, '"its tests run" — not judged')
        self.assertIn('"its tests all run" — not a criterion of', output)
        self.account([self.met(DONE[0]), self.met(DONE[1]), self.met(DONE[1])])
        self.assertExit(1, "judged 2 times")

    def test_CheckAccount_MetCitingPlanAccountOrDecisions_ExitsOne(self):
        for cited in (SPEC + ":1", ACCOUNT + ":1", ".proj/decisions/2026-12-25-abcd.yaml:1",
                      ".proj/specs/planned/next.yaml:1"):
            with self.subTest(cited=cited):
                self.account([self.met(DONE[0], cited), self.met(DONE[1])])
                self.assertExit(1, "a plan is not evidence")

    def test_CheckAccount_MetOnObservationOnly_ExitsOne(self):
        self.account([self.met(DONE[0], "observed: ran the tool by hand, 2026-12-25"), self.met(DONE[1])])
        self.assertExit(1, "met needs one path the script can open")

    def test_CheckAccount_MetOnUncheckedQualifierOnly_ExitsOne(self):
        self.account([self.met(DONE[0], "absent:src/far.py:3"), self.met(DONE[1])])
        self.assertExit(1, "met needs one path the script can open")
        # a declared root that exists in this checkout is opened and counts
        self.account([self.met(DONE[0], "other:docs/x.md:1"), self.met(DONE[1])])
        self.assertExit(0)

    def test_CheckAccount_UnmetWithoutReason_ExitsOne(self):
        self.account([{"criterion": DONE[0], "verdict": "unmet"}, self.met(DONE[1])])
        self.assertExit(1, "needs a reason")
        self.account([{"criterion": DONE[0], "verdict": "unmet", "reason": "the PR shows no test run"},
                      {"criterion": DONE[1], "verdict": "not_applicable", "reason": "no tests in this repo"}])
        self.assertExit(0)

    def test_CheckAccount_EvidencePastEndOfFile_ExitsOne(self):
        self.account([self.met(DONE[0], "src/thing.py:11"), self.met(DONE[1])])
        self.assertExit(1, "past the end of a 10-line file")

    # --- shape and the foreign plan --------------------------------------------------------

    def test_unknown_verdict_is_a_problem(self):
        self.account([{"criterion": DONE[0], "verdict": "partly", "reason": "r"}, self.met(DONE[1])])
        self.assertExit(1, "verdict 'partly' is not one of met, unmet, not_applicable")

    def test_met_without_evidence_is_a_problem(self):
        self.account([{"criterion": DONE[0], "verdict": "met"}, self.met(DONE[1])])
        self.assertExit(1, "met cites no evidence")

    def test_missing_plan_is_a_usage_error(self):
        self.account([self.met(DONE[0]), self.met(DONE[1])], plan="nowhere.yaml")
        self.assertExit(2, "plan names no file or directory")

    def test_foreign_plan_items_must_stand_verbatim_in_a_plan_file(self):
        self.write("openspec/changes/add-x/specs/x/spec.md",
                   "## ADDED Requirements\n### Requirement: X\n#### Scenario: X is shown\n- **WHEN** a\n- **THEN** b\n")
        self.write("openspec/changes/add-x/tasks.md", "- [ ] 1.1 build x\n")
        items = ["Scenario: X is shown", "Scenario: X is hidden"]
        path = "acceptance/add-x.yaml"
        self.account([self.met(i) for i in items], plan="openspec/changes/add-x", source=items, path=path)
        output = self.assertExit(1, '"Scenario: X is hidden" stands verbatim in no file of the plan', path)
        self.assertNotIn('"Scenario: X is shown" stands', output)

    def test_foreign_plan_directory_is_refused_as_evidence(self):
        self.write("openspec/changes/add-x/tasks.md", "#### Scenario: X is shown\n")
        items = ["Scenario: X is shown"]
        path = "acceptance/add-x.yaml"
        self.account([self.met(items[0], "openspec/changes/add-x/tasks.md:1")],
                     plan="openspec/changes/add-x", source=items, path=path)
        self.assertExit(1, "a plan is not evidence", path)
        self.account([self.met(items[0])], plan="openspec/changes/add-x", source=items, path=path)
        self.assertExit(0, None, path)

    def test_check_evidence_missing_means_the_check_did_not_run(self):
        self.assertIsNone(check_account.load_check_evidence(os.path.join(self.root, "nope.py")))
        saved = check_account.ce
        check_account.ce = None
        try:
            self.account([self.met(DONE[0]), self.met(DONE[1])])
            self.assertExit(3, "did not run")
        finally:
            check_account.ce = saved

    def test_the_openspec_example_account_holds(self):
        example = os.path.join(HERE, os.pardir, "examples", "openspec")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_account.main(["--repo-root", example,
                                       os.path.join(example, "acceptance", "add-greeting-flag.yaml")])
        self.assertEqual(0, code, out.getvalue() + err.getvalue())

    def test_the_template_parses_and_names_every_field(self):
        template = os.path.join(HERE, os.pardir, os.pardir, os.pardir, "templates", "runs", "acceptance.yaml")
        with open(template, encoding="utf-8") as handle:
            body = handle.read()
        document = yaml.safe_load(body)
        self.assertEqual({"plan", "criteria_source", "criteria"}, set(document))
        self.assertEqual({"criterion", "verdict", "evidence"}, set(document["criteria"][0]))
        self.assertIn("# reason:", body)

    # --- older done keys and mapping criteria (2026-12-25-c0c7) --------------------------------

    def spec_with(self, **keys):
        self.write(SPEC, yaml.safe_dump(dict({"spec": "2026-12-25-abcd", "goal": "g"}, **keys)))

    def test_SpecSource_DoneWhenOrDefinitionOfDone_ReadsThem(self):
        for key in ("done_when", "definition_of_done"):
            self.spec_with(**{key: DONE})
            self.account([self.met(DONE[0]), self.met(DONE[1])])
            self.assertExit(0, "acceptance account holds")

    def test_SpecSource_NoDoneKey_NamesTheKeysLookedFor(self):
        self.spec_with(steps=["s"])
        self.account([])
        self.assertExit(1, "no criteria to judge under done:, done_when:, definition_of_done:")

    def test_SpecSource_DoneBeforeDoneWhen_ReadsDone(self):
        self.spec_with(done=DONE, done_when=["an older line"])
        self.account([self.met(DONE[0]), self.met(DONE[1])])
        self.assertExit(0, "acceptance account holds")
        self.account([self.met("an older line")])
        self.assertExit(1, '"an older line" — not a criterion of')

    def test_CheckAccount_LegacyMappingCriterionCopied_Matches(self):
        # Old specs only: the schema keeps done items as strings.
        mapping = {"when": "a thing is asked for", "then": "it exists"}
        self.spec_with(done=[mapping, DONE[1]])
        self.account([self.met({"then": "it exists", "when": "a thing is asked for"}), self.met(DONE[1])])
        self.assertExit(0, "acceptance account holds")
        self.account([self.met({"when": "a thing is asked for", "then": "it is there"}), self.met(DONE[1])])
        self.assertExit(1, "not judged")


if __name__ == "__main__":
    unittest.main()
