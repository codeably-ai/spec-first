#!/usr/bin/env python3
"""Check an acceptance account: every criterion judged once, verbatim, with evidence that resolves.

The account (templates/runs/acceptance.yaml) names the plan that was built, where its criteria
come from, and one verdict per criterion. This script checks the account's shape, not the
judgement:

- every criterion of `criteria_source` appears in `criteria[]` exactly once and verbatim, and no
  other criterion does. A spec's path as source: its `done:` list, or in an older spec its
  `done_when:` or `definition_of_done:` (the first present). A mapping criterion is matched as written. A list as source (another
  method's plan): each item must also stand verbatim in a file of the plan;
- every verdict is met, unmet or not_applicable; a verdict other than met carries a reason;
- every evidence passes review-spec's check() (paths are files, lines inside them, observations
  dated, qualifiers declared in evidence_roots:). The plan, the account itself, the spec's
  decisions/{id}.yaml and specs/planned/ and specs/active/ are refused as evidence; for another
  method's plan its whole directory is;
- met cites at least one path the script opened: in this repository, or under an evidence root
  that exists in this checkout. An observation or an unchecked qualifier alone is not enough.

Paths in the account are relative to the repository root.

Usage:
  check-account.py [--repo-root DIR] [--evidence-root NAME=PATH ...] ACCOUNT

Exit codes: 0 clean, 1 problems found, 2 usage error, 3 the check did not run (no PyYAML, or
review-spec's check-evidence.py not found beside this skill).
"""

import argparse
import collections
import importlib.util
import os
import sys

try:
    import yaml
except ImportError:
    print("acceptance check did not run: needs PyYAML (pip install pyyaml)", file=sys.stderr)
    sys.exit(3)

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK_EVIDENCE = os.path.join(HERE, os.pardir, os.pardir, "review-spec", "scripts", "check-evidence.py")
VERDICTS = ("met", "unmet", "not_applicable")
DONE_KEYS = ("done", "done_when", "definition_of_done")


def load_check_evidence(path=CHECK_EVIDENCE):
    """review-spec's check-evidence.py as a module (its name has a hyphen); None when missing."""
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("check_evidence", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ce = load_check_evidence()


def text(value):
    return "" if value is None else value if isinstance(value, str) else str(value)


def relative(path, root):
    return os.path.relpath(os.path.abspath(path), root).replace(os.sep, "/")


def plan_files(plan_path):
    """Every file of a foreign plan: the plan file itself, or each file under its directory."""
    if os.path.isfile(plan_path):
        return [plan_path]
    found = []
    for directory, subdirs, files in os.walk(plan_path):
        subdirs[:] = sorted(d for d in subdirs if d != ".git")
        found.extend(os.path.join(directory, name) for name in sorted(files))
    return found


def read_text(path):
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8", errors="replace")


class Source:
    """What the criteria are checked against: the expected list, refused prefixes, evidence roots."""

    def __init__(self, expected, refused, roots, problems):
        self.expected = expected
        self.refused = refused
        self.roots = roots
        self.problems = problems


def done_criteria(document):
    """A spec's criteria: the first of DONE_KEYS it carries; a mapping item stays a mapping."""
    for key in DONE_KEYS:
        if document.get(key):
            return [criterion_key(item) for item in document[key]]
    return []


def criterion_key(item):
    """The form two criteria are compared in: text, or a mapping rendered with sorted keys."""
    if isinstance(item, dict):
        return yaml.safe_dump(item, sort_keys=True, allow_unicode=True, default_flow_style=True).strip()
    return text(item)


def spec_source(spec_rel, plan_rel, account_rel, repo_root):
    spec_path = os.path.join(repo_root, spec_rel)
    if not os.path.isfile(spec_path):
        raise ce.UsageError("criteria_source names no file: %s" % spec_rel)
    document = ce.load_yaml(spec_path) or {}
    if not isinstance(document, dict):
        raise ce.UsageError("%s is not a spec" % spec_rel)
    expected = done_criteria(document)
    refused = [plan_rel, account_rel, spec_rel]
    roots = {}
    meta = ce.meta_dir_of(spec_path)
    if meta:
        meta_rel = relative(meta, repo_root)
        spec_id = text(document.get("spec"))
        if spec_id:
            refused.append("%s/decisions/%s.yaml" % (meta_rel, spec_id))
        refused += ["%s/specs/planned/" % meta_rel, "%s/specs/active/" % meta_rel]
        roots = dict(ce.context_roots(meta))
    problems = [] if expected else ["%s has no criteria to judge under %s" % (
        spec_rel, ", ".join(k + ":" for k in DONE_KEYS))]
    return Source(expected, refused, roots, problems)


def foreign_source(items, plan_rel, account_rel, repo_root):
    plan_path = os.path.join(repo_root, plan_rel)
    plan_dir = plan_rel if os.path.isdir(plan_path) else os.path.dirname(plan_rel)
    refused = [account_rel] + ([plan_dir.rstrip("/") + "/"] if plan_dir else [plan_rel])
    corpus = [read_text(path) for path in plan_files(plan_path)]
    expected = [text(item) for item in items]
    problems = ['"%s" stands verbatim in no file of the plan %s' % (item, plan_rel)
                for item in expected if not any(item in body for body in corpus)]
    if not expected:
        problems.append("criteria_source lists no criteria")
    return Source(expected, refused, {}, problems)


def checked_path(reference, policy):
    """True when the script opened the reference's file: not refused, base exists, file exists."""
    if reference.qualifier is None and any(reference.path.startswith(p) for p in policy.refused_prefixes):
        return False
    base = policy.base_for(reference.qualifier)
    return isinstance(base, str) and os.path.isfile(os.path.join(base, reference.path))


def criterion_problems(entry, policy):
    verdict = text(entry.get("verdict"))
    evidence = text(entry.get("evidence")).strip()
    problems = []
    if verdict not in VERDICTS:
        problems.append("verdict '%s' is not one of %s" % (verdict, ", ".join(VERDICTS)))
    if verdict != "met" and not text(entry.get("reason")).strip():
        problems.append("a verdict other than met needs a reason")
    if verdict == "met" and not evidence:
        problems.append("met cites no evidence")
    if evidence:
        problems += [reason + ("" if path is None else ": " + path) for reason, path in ce.check(evidence, policy)]
        references = ce.read(evidence)[0]
        if verdict == "met" and not any(checked_path(r, policy) for r in references):
            problems.append("met needs one path the script can open, in this repository or an evidence root "
                            "present in this checkout; an observation or an unchecked qualifier alone proves nothing")
    return problems


def check_account(account, repo_root, overrides):
    """Every problem of one account, each as a printable line."""
    document = ce.load_yaml(account)
    if not isinstance(document, dict):
        raise ce.UsageError("%s is not an acceptance account" % account)
    account_rel = relative(account, repo_root)
    plan_rel = text(document.get("plan")).strip()
    if not plan_rel or not os.path.exists(os.path.join(repo_root, plan_rel)):
        raise ce.UsageError("%s: plan names no file or directory: '%s'" % (account, plan_rel))
    source_value = document.get("criteria_source")
    if isinstance(source_value, str) and source_value.strip():
        source = spec_source(source_value.strip(), plan_rel, account_rel, repo_root)
    elif isinstance(source_value, list):
        source = foreign_source(source_value, plan_rel, account_rel, repo_root)
    else:
        raise ce.UsageError("%s: criteria_source is a spec's path or a list of criteria" % account)
    source.roots.update(overrides)
    policy = ce.Policy(repo_root, source.roots, source.refused)

    failures = ["%s: %s" % (account, problem) for problem in source.problems]
    entries = document.get("criteria") or []
    if not isinstance(entries, list):
        raise ce.UsageError("%s: criteria: is a list" % account)
    entries = [e for e in entries if isinstance(e, dict)]
    judged = collections.Counter(criterion_key(e.get("criterion")) for e in entries)
    for criterion in source.expected:
        if judged[criterion] == 0:
            failures.append('%s: "%s" — not judged (missing, or its wording changed)' % (account, criterion))
        elif judged[criterion] > 1:
            failures.append('%s: "%s" — judged %d times' % (account, criterion, judged[criterion]))
    for criterion in judged:
        if criterion not in source.expected:
            failures.append('%s: "%s" — not a criterion of %s' % (
                account, criterion, source_value if isinstance(source_value, str) else "the confirmed list"))
    for entry in entries:
        criterion = criterion_key(entry.get("criterion"))
        failures += ['%s: "%s" — %s' % (account, criterion, p) for p in criterion_problems(entry, policy)]
    return failures


def main(argv):
    parser = argparse.ArgumentParser(description="Check an acceptance account against its plan and the repository.")
    parser.add_argument("account", metavar="ACCOUNT")
    parser.add_argument("--repo-root", help="repository root paths resolve against (default: git toplevel)")
    parser.add_argument("--evidence-root", action="append", default=[], metavar="NAME=PATH",
                        help="map a qualifier to a path relative to the repository root, over evidence_roots:")
    args = parser.parse_args(argv)
    if ce is None:
        print("acceptance check did not run: review-spec's check-evidence.py not found at %s"
              % os.path.normpath(CHECK_EVIDENCE), file=sys.stderr)
        return 3
    try:
        overrides = {}
        for item in args.evidence_root:
            name, sep, path = item.partition("=")
            if not sep or not name:
                raise ce.UsageError("--evidence-root takes NAME=PATH, got '%s'" % item)
            overrides[name] = path
        if not os.path.isfile(args.account):
            raise ce.UsageError("no such account: %s" % args.account)
        repo_root = os.path.abspath(args.repo_root or ce.git_toplevel(args.account))
        failures = check_account(args.account, repo_root, overrides)
    except (ce.UsageError, ce.LegacyLayout) as error:
        print("check-account: %s" % error, file=sys.stderr)
        return 2
    for failure in failures:
        print(failure)
    if failures:
        print("%d acceptance problem(s)" % len(failures), file=sys.stderr)
        return 1
    print("acceptance account holds: %s" % args.account)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
