# Done

One line per finished spec, newest first: `- {id}: {what shipped, in what area} -> {pointer to the spec}`.
Search it for the area you touch; never read it front to back. Merged with merge=union (.gitattributes):
add or replace your own line, never reorder the others.

- 2026-12-25-2301a: accept-spec optional again: apply-spec checks its own done list and offers the judge, deliver-spec/deliver-series need no account, an unmet verdict is the user's call (no draft path); workflow, prompt.md, AGENTS.md, update-project 3m, README -> .spec-first/specs/done/2026-12-25-2301a-acceptance-optional.yaml
- 2026-12-25-c0c7: accept-spec in the flow: apply-spec step 9 runs it, deliver-spec commits its account, deliver-series accepts per spec; reads done_when:/definition_of_done:; not_applicable only for gate/release/deploy/live lines; review-spec refuses such done lines -> .spec-first/specs/done/2026-12-25-c0c7-acceptance-in-flow.yaml
- 2026-12-25-0787: accept-spec, opt-in and standalone: a fresh agent judges every done criterion, check-account.py checks the account (templates/runs/acceptance.yaml), an OpenSpec example, acceptance-tests verify stage; wiring deferred; release 2.10.0 -> .spec-first/specs/done/2026-12-25-0787-acceptance-check-skill.yaml
- 2026-12-02-c6ab: The visible name is codeably: README graphics (codeably.svg), field report, FAQ, examples/codeably, a codeably-skills evidence case, site key codeablyUrl; Agent Smith only as the former name -> .spec-first/specs/done/2026-12-02-c6ab-codeably-name-visible.yaml
- 2026-11-30-5c1e: Repository links name codeably-ai/spec-first and codeably-ai/codeably, the workflow example names .codeably/, README and website say codeably; release 2.9.2 -> .spec-first/specs/done/2026-11-30-5c1e-repo-links-codeably.yaml
- 2026-11-26-370d: Done index migration follows symlinks, migrates list-form state.done, reports skipped ids; workflow and deliver-spec say done.md; release 2.9.1 -> .spec-first/specs/done/2026-11-26-370d-done-index-migration-fixes.yaml
- 2026-11-26-462ab: Done index in contexts/<name>/done.md, done.md and MEMORY.md merge=union; update-project 3l migrates it with migrate-done-index.py; release 2.9.0 -> .spec-first/specs/done/2026-11-26-462ab-done-index-union-merge.yaml
- 2026-10-28-55d7: README contents table under the header: get started, understand it, look it up, every section linked -> .spec-first/specs/done/2026-10-28-55d7-readme-contents.yaml
- 2026-10-28-eff7: README front page: what it is, install and use before why; workflow and over-time images and banner in GitHub light/dark; website content (benefits, review, series, Agent Smith figures, agent prompt, FAQ); repo description and topics -> .spec-first/specs/done/2026-10-28-eff7-readme-front-page.yaml
- 2026-10-28-4dec: Release 2.8.1: agents read each context.yaml down to state: and search state.done instead of reading it; template, AGENTS.md, skills, README; update-project 3k -> .spec-first/specs/done/2026-10-28-4dec-read-order-index-search.yaml
- 2026-10-27-84f4d: Release 2.8.0: every version field, update-project 3j offering AGENTS.md and gate: git with the installer, migration table and paths end in 3j -> .spec-first/specs/done/2026-10-27-84f4d-release-2-8-0.yaml
- 2026-10-27-84f4c: AGENTS.md is the agent-neutral instructions file, CLAUDE.md imports it; every step says how to do it by hand; bootstrap writes both; README and site name the git hook -> .spec-first/specs/done/2026-10-27-84f4c-agents-md-instructions.yaml
- 2026-10-27-84f4b: Commit gate as a git commit-msg hook: --commit-msg mode, gate: git, install-git-hook.py copying the gate into each clone; PreToolUse steps aside only where the hook is installed -> .spec-first/specs/done/2026-10-27-84f4b-gate-git-hook.yaml
- 2026-10-27-84f4a: Manifests: homepage spec-first.dev, repository GitHub -> .spec-first/specs/done/2026-10-27-84f4a-plugin-homepage.yaml
- 2026-10-27-8d39a: The plugin repo runs its own method: .spec-first/ with contexts, verify stages, migrated p0001 and decisions, CLAUDE.md -> .spec-first/specs/done/2026-10-27-8d39a-methodology-self-hosting.yaml
- p0001: v2.0 layout: contexts/<name>/ per stack, one YAML decision file per spec -> .spec-first/specs/done/p0001-contexts-and-yaml-decisions.yaml
