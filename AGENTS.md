# specification-first-agentic-development -- AI Agent Instructions

This file is the project's AGENTS.md: Codex, Cursor, Copilot and other coding agents read it at the
start of a session. Claude Code reads it through CLAUDE.md, which imports it with `@AGENTS.md`. Where a
step names a spec-first plugin command (Claude Code only), the same step says how to do it by hand.

## Context Files (read in this order)

1. **Every** `.spec-first/contexts/<name>/context.yaml` (glob `contexts/*/context.yaml`) -- read it down to `state:` for architecture, stack and integrations PER stack. Beside it, `done.md` is the done index, one line per finished spec with a pointer to it: search it for the area you touch, never read it front to back
2. **Every** `.spec-first/contexts/<name>/coding-principles.md` -- code quality rules per stack (ALWAYS follow)
3. `.spec-first/specs/active/*.yaml` -- the spec being implemented (its `applies_to:` names the dominant context)
4. `.spec-first/decisions/*.yaml` -- past decisions, one YAML per spec or run (read the active spec's file and its `requires:` chain)
5. `.spec-first/memory/MEMORY.md` -- the experiential-memory index, one line per recorded fact; recall detail from `.spec-first/memory/<name>.md` on demand when a line touches your task

## Spec Directory Structure

```
.spec-first/specs/
  done/       # completed specs (historical reference)
  active/     # spec currently being worked on
  planned/    # upcoming specs with requirements
```

## Experiential Memory (remember / recall)

`.spec-first/memory/` holds typed Markdown facts: one file per memory with
frontmatter `name` (kebab-slug = filename), `description` (one line), and
`metadata.type` (`feedback` = how the operator wants the agent to work,
ratification required; `project` = goals/constraints/state not derivable from
code or git; `reference` = external pointers). `MEMORY.md` is the index --
one line per memory, content never in the index.

- **Recall before re-deriving**: when the index hints at a fact you are about
  to work out from scratch, read the entry file instead.
- **Remember sparingly**: store what code and git cannot already tell the
  next agent -- one fact per file; check the index for an existing entry and
  update rather than duplicate; delete a memory that turns out wrong; link
  related memories as `[[slug]]` (a cited slug requires its committed
  definition). A new or changed `feedback` entry is a PROPOSAL until the
  operator ratifies it.
- **Memory vs decision**: a decision records a CHOICE (`decisions/`); a
  memory records a transferable FACT or RULE. Never duplicate one into the
  other.

## Implementation Workflow (follow this order for every spec)

1. **Write spec first** -- create `.spec-first/specs/planned/{id}-slug.yaml` with goal, `applies_to:`, steps, and definition of done BEFORE writing any code. No exceptions. The id is today's UTC date plus four random hex digits, e.g. `2026-08-24-8a3f`. (Plugin: `/spec-first:create-spec`.)
2. **A worktree per spec** -- commit the spec and its planned entry on branch `spec/{id}` in a new worktree cut from the default branch (`git worktree add -b spec/{id} ../<repo>-{id} origin/main`); all work on the spec happens there.
3. **Review the spec** -- before any code. (Plugin: `/spec-first:review-spec`.) By hand: run the evidence check, `python3 <spec-first clone>/skills/review-spec/scripts/check-evidence.py <spec>` (needs python3 and PyYAML), until it is clean; then open a fresh session with no history of this conversation, give it the spec, the goal in two or three sentences and the brief below, and apply its cuts. Build only on BUILD, or BUILD WITH CUTS with every cut applied.
4. **Move to active** -- move the spec file from `planned/` to `active/` when starting work.
5. **Plan first** -- explore codebase, design approach, get user approval before coding. (Plugin: `/spec-first:apply-spec` runs steps 4 to 12.)
6. **Implement step by step** -- contracts/models first, then implementation, then wiring, then tests.
7. **Build after each step** -- fix errors immediately, don't accumulate them.
8. **Test what you changed** -- the build and the affected tests while iterating; zero failures before moving on. The full `verify:` stages run once, at the spec commit, by the commit gate: the plugin's hook (`gate: plugin`, the default), the git commit-msg hook in this clone (`gate: git`, for every agent; install it with `python3 <spec-first clone>/hooks/install-git-hook.py`), or the project's own (`gate: project`). Without any of them, run the `verify:` commands by hand before the spec commit.
9. **Log decisions** -- one YAML per spec at `.spec-first/decisions/{id}.yaml`; each entry: what was chosen, what alternatives existed, and why. (Plugin: `/spec-first:log-decision`.)
10. **Update state** -- remove the spec from `planned`/`active` in the relevant context's `context.yaml` and add its line to `contexts/<name>/done.md`: `- {id}: {what shipped} -> {pointer}`, newest first. `done.md` and `memory/MEMORY.md` merge with `merge=union` (`.gitattributes`).
11. **Move to done** -- move the spec file from `active/` to `done/`.
12. **Accept** -- a fresh agent that did not build the change judges every done criterion met, unmet or not_applicable, with evidence. (Plugin: `/spec-first:accept-spec`, run by apply-spec.) By hand: `git add -A`, open a fresh session with no history of the build, give it the spec, its done criteria verbatim, the base (`git merge-base HEAD origin/main`), the account path `.{project}/runs/{id}-acceptance.yaml` and the acceptance brief below, then run `python3 <spec-first clone>/skills/accept-spec/scripts/check-account.py <account>` until it exits 0. An unmet criterion gets one fix and a new judge; still unmet ships as a draft pull request with a Not delivered section.
13. **Deliver** -- one commit `feat: {short description} ({id})` through the gate, its verdict read in `spec-first-gate.log` in the git common directory, then push and open the pull request. (Plugin: `/spec-first:deliver-spec`.) `git commit --no-verify` skips the git hook: don't use it on a spec commit.

### The review brief

Give the fresh reviewer this text verbatim:

> Attack this spec before anyone builds it. Open every cited file around the cited lines — a valid citation is not a true claim. Follow every field, setting and value the spec touches to its sinks: who reads it, who writes it, what else breaks. Extract archives and generated files before reasoning about them. Check every step against the code as it is, not as the spec says it is. Answer with exactly one verdict — BUILD, BUILD WITH CUTS, or REFUSE — and back each finding with file:line evidence. For BUILD WITH CUTS name each cut precisely. REFUSE is a successful result when the spec is wrong. Check `upgrade_impact:` against what the steps will change: a new required setting, a changed default, a migration old instances cannot run beside, or a deploy file an operator must edit is an upgrade impact, and it is either opt-in or argued in the spec. A spec that consolidates or changes existing behaviour without a characterisation step is a finding. Every done line is checkable in the repository once the change is built: a line only the commit gate, a full-suite run, a release, a deploy or a live check can show belongs in `proven_live:` or to the gate, and a part left to a later spec belongs in `scope.out`; such a line in `done:` is a finding.

### The acceptance brief

Give the fresh judge this text verbatim:

> Judge whether this change delivered its plan. You did not build it, so read the plan, then `git diff --cached {base}` and the code it touches as it stands now; the builder's summary, commit message and decision log are claims, not evidence. For every criterion, verbatim and in the order given, write one entry into the account's `criteria:` list: `criterion` (a criterion that is a mapping is copied as a mapping), `verdict` (met, unmet or not_applicable), `evidence`, and `reason` unless the verdict is met. Evidence is `path:lines` of the code that does it and of the test that proves it, entries separated by `;`; run the tests you cite where you can, and record the run as `observed: {what you ran and saw}, {yyyy-MM-dd}` beside a path. met needs at least one path you opened. The plan, this account and the spec's decisions file are not evidence. A criterion done only in part, done differently, or only claimed is unmet, with the gap in one line as its reason. not_applicable is only for a line about the commit gate, a full-suite run, a release, a deploy or a live check, which nothing shows before the commit; its reason names which. A line that joins such a part to something you can check is judged on that part, and its evidence names the part left to the gate or the live check; only what nothing but the gate or a live run can show is left to them, and the rest needs its code and its test like any criterion. Anything else you cannot confirm here is unmet, never not_applicable. When in doubt, answer unmet: an unmet verdict costs one fix, a false met ships the gap. Write the entries and leave every other field of the account as it is.

## Key Rules

- **English only** -- all code, comments, docs, exceptions, logs, commit messages.
- **No over-engineering** -- only build what the spec requires, nothing more.
- **Tests** -- every new public method gets at least one test.
- **Follow each context's coding-principles.md** -- these are constraints, not suggestions.

## This repository

- The plugin's own specs, decisions and memory live under `.spec-first/`. The root `templates/`,
  `skills/`, `hooks/` and `examples/` are the plugin payload.
- The verify stages in each `.spec-first/contexts/*/context.yaml` are the checks a spec commit must pass.
  With plugin 2.7.0 or later installed, its commit gate runs them; with an older plugin, run them by hand
  from the repository root before the spec commit. The evidence check and the git hook installer are in
  this repository itself: skills/review-spec/scripts/ and hooks/.
