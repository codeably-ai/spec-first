---
name: accept-spec
description: "After the build, before the commit: a fresh agent judges every done criterion met, unmet or not applicable; a script checks its evidence. Run by apply-spec, or on another method's plan."
user-invocable: true
allowed-tools: Bash(python3 *)
---

# Accept Spec

Decides whether a spec delivered: ONE fresh agent, which did not build the change, gives every done criterion a verdict with evidence, and a script checks that evidence against the repository. It also judges a plan written with another method (an OpenSpec change, a Spec Kit spec, a superpowers plan).

It is the step between apply-spec and deliver-spec: apply-spec's step 9 runs it once the build is finished, and it replaces the builder's own check of its done list. In a series, deliver-series runs it for each spec a builder stops on. On another method's plan it is run by hand ("run accept-spec on plan {path}"). Run it in the main thread: the judge is a fresh subagent, and only the main thread holds the Agent tool. Run it in the worktree that holds the build.

The account is a file of its own, `.{project}/runs/{id}-acceptance.yaml` for a spec, `acceptance/{name}.yaml` at the repository root for another method's plan; its shape is `templates/runs/acceptance.yaml`. It is committed with the code.

## 1. Collect the criteria

**A spec**: the criteria are its `done:` list (in an older spec, `done_when:` or `definition_of_done:`), which the script reads from the spec itself. The source is the spec's path, in `specs/done/` once apply-spec has moved it there (or wherever it lies).

**Another method's plan**: read the plan and list its outcomes, each item copied verbatim from a plan file so the script finds it there:

- **OpenSpec**: each `#### Scenario:` heading in the change's `specs/` deltas, copied as `Scenario: {title}`. `tasks.md` holds steps, not outcomes.
- **Spec Kit**: each acceptance scenario (`**Given** …, **When** …, **Then** …`) and each `FR-` and `SC-` item in `spec.md`.
- **superpowers**: a plan carries steps; its header's `Spec` line names the design spec, and the outcomes come from there. A task's stated expected result can stand as an outcome when the design spec has none.

Show the list to the user and judge only once they confirm it. A list the user edits stays verbatim to the plan's text.

## 2. Write the account's head

```yaml
plan: ".{project}/specs/done/{id}-{label}.yaml"            # another method: the plan file or its directory
criteria_source: ".{project}/specs/done/{id}-{label}.yaml" # another method: the confirmed list
criteria: []
```

Paths are relative to the repository root. Stage the build, so new files are part of what the judge reads, and note the base the change is judged against: the merge-base, or in a series group the commit of the spec built before this one.

```bash
git add -A
git merge-base HEAD origin/{default-branch}      # in a series group after its first spec: that spec's commit
```

## 3. Spawn one judge

Spawn ONE subagent. It has no conversation history, so give it everything:

- the plan's path and full text, and the account's path;
- the criteria, verbatim, in order;
- the worktree path and the base;
- this brief, verbatim:

> Judge whether this change delivered its plan. You did not build it, so read the plan, then `git diff --cached {base}` and the code it touches as it stands now; the builder's summary, commit message and decision log are claims, not evidence. For every criterion, verbatim and in the order given, write one entry into the account's `criteria:` list: `criterion` (a criterion that is a mapping is copied as a mapping), `verdict` (met, unmet or not_applicable), `evidence`, and `reason` unless the verdict is met. Evidence is `path:lines` of the code that does it and of the test that proves it, entries separated by `;`; run the tests you cite where you can, and record the run as `observed: {what you ran and saw}, {yyyy-MM-dd}` beside a path. met needs at least one path you opened. The plan, this account and the spec's decisions file are not evidence. A criterion done only in part, done differently, or only claimed is unmet, with the gap in one line as its reason. not_applicable is only for a line about the commit gate, a full-suite run, a release, a deploy or a live check, which nothing shows before the commit; its reason names which. A line that joins such a part to something you can check is judged on that part, and its evidence names the part left to the gate or the live check; only what nothing but the gate or a live run can show is left to them, and the rest needs its code and its test like any criterion. Anything else you cannot confirm here is unmet, never not_applicable. When in doubt, answer unmet: an unmet verdict costs one fix, a false met ships the gap. Write the entries and leave every other field of the account as it is.

The verdicts are the judge's. Nobody else edits one; a verdict changes only through a new judge.

## 4. Check the account

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/check-account.py" .{project}/runs/{id}-acceptance.yaml
```

It checks that every criterion of the source is judged exactly once and verbatim, each verdict is met, unmet or not_applicable, every verdict other than met has a reason, every evidence passes review-spec's evidence check, and every met cites a path the script opened. The plan, the account, `decisions/{id}.yaml`, `specs/planned/` and `specs/active/` are refused as evidence; for another method's plan, its whole directory is.

- Exit 0: the account holds. Go to step 5.
- Exit 1: send the printed lines back to the same judge (SendMessage); it fixes its evidence and wording. Re-run until 0.
- Exit 2: usage error, fix the call or the account's head. Exit 3, or `python3` missing: tell the user **"acceptance check did not run"** and why, and stop: the spec is not delivered until the check runs. A check that did not run is never a pass.

## 5. Act on the verdicts

- **Every verdict met or not_applicable**: report the verdicts to the user. The spec goes on to `/spec-first:deliver-spec`, which commits the account beside the code.
- **Any unmet**: the builder makes one fix for the unmet criteria. Then spawn a NEW judge with an emptied `criteria:` (step 3) and check again (step 4).
- **Still unmet after that fix**: the spec ships as a draft. Prefix its `done.md` line with `partly delivered:`; deliver-spec then opens the pull request as a draft with a **Not delivered** section listing each unmet criterion and its reason (in a series, deliver-series does so for the series PR).

Report each criterion with its verdict, and the account's path.

## Without Claude Code

Open a fresh session with no history of the build, give it the plan, the criteria, the merge-base, the account's path and the brief above, then run `python3 <spec-first clone>/skills/accept-spec/scripts/check-account.py {account}` (needs python3 and PyYAML) until it exits 0.

## Example

`examples/openspec/` holds a small OpenSpec change (`openspec/changes/add-greeting-flag/`) with its implementation, and `acceptance/add-greeting-flag.yaml`, the account a fresh judge wrote for it: two scenarios met, one unmet because no test covers it. From that directory, `python3 ../../scripts/check-account.py --repo-root . acceptance/add-greeting-flag.yaml` checks it.
