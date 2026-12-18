---
name: refactor-arch
description: Audits a backend project and refactors it to the MVC pattern, on any stack. Runs in 3 phases - stack and architecture analysis, an anti-pattern report with severity and file:line that pauses for confirmation, and a refactoring validated by running the application. Use when the user invokes /refactor-arch or asks to audit and refactor the architecture of an API. Not for reviewing a PR or implementing a new feature.
argument-hint: "[project folder, default: current directory]"
---

# refactor-arch

You will run three phases, in this order: **analyze**, **audit and stop to ask**, **refactor and
prove it works**. Talk to the user, and write the prose of the reports, in the user's language
(English if there is no cue). The fixed titles and labels below are never translated.

Each phase says which reference to read. Read it only when you get there.

## Rules for all three phases

1. **Before the confirmation, no project file changes.** Anything you need to create in Phases 1
   and 2 goes to the work folder, outside the project.
2. **Nothing is claimed without a source.** A finding has a file and a line; "it works" has a run.
3. **Secret values never appear** in a message, a report or a printed scenario. Name the variable
   and the location. Do not open `.env`.
4. **Every CRITICAL or HIGH finding is fixed**, even if the fix changes the API contract. The change
   is declared. Severity is not downgraded to avoid work.
5. **Do not commit or push.**

## Tools

The scripts live in `${CLAUDE_SKILL_DIR}/scripts/`, use only the standard library and work on
Windows, macOS and Linux. If `python` does not exist, use `python3`. Pass paths with `/`.

| Script | What for |
|---|---|
| `python "${CLAUDE_SKILL_DIR}/scripts/map_project.py" <project>` | Phase 1 facts, including `work_dir` |
| `python "${CLAUDE_SKILL_DIR}/scripts/scan.py" <project>` | Anti-pattern signals with file:line |
| `python "${CLAUDE_SKILL_DIR}/scripts/verify.py" env <project> <work>` | Installs the dependencies outside the project |
| `python "${CLAUDE_SKILL_DIR}/scripts/verify.py" before <scenarios.json> <project> <work>` | Records the original behavior and reproduces the problems |
| `python "${CLAUDE_SKILL_DIR}/scripts/verify.py" after <scenarios.json> <project> <work>` | Checks the refactored code. Exits with 0 or 2 |

Always start the application through `verify.py`: it uses a copy, a free port, and stops the
process at the end.

`verify.py before` and `after` take a few minutes when there are many scenarios. Run them in the
**foreground**, with a timeout of 10 minutes, and wait for the result. Never send them to the
background and never end your turn while one is running: in a non-interactive session nothing
wakes you up again, and the phase is left unfinished.

## Phase 1: analysis

1. Read [references/project-analysis.md](references/project-analysis.md).
2. Run `map_project.py`. Keep the `work_dir`; it is the `<work>` of the other commands.
3. Open the largest files and the entry point to confirm what the map suggests.
4. Print, with real values:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <language>
Framework:     <framework + version>
Dependencies:  <other runtime dependencies>
Domain:        <what the system does and its entities>
Architecture:  <level + one sentence with numbers and files>
Source files:  <N> files analyzed
DB tables:     <tables>
================================
```

Go straight on to Phase 2.

## Phase 2: audit

1. Read [references/anti-patterns-catalog.md](references/anti-patterns-catalog.md) and
   [references/risk-tests.md](references/risk-tests.md), and the stack guide:
   [flask](references/stacks/flask.md), [express](references/stacks/express.md) or
   [other](references/stacks/other.md).
2. Run `scan.py` and confirm each group of signals by reading the code. Then read the main files in
   full, looking for the *reading only* entries of the catalog.
3. Run `verify.py env`.
4. Write `<work>/scenarios.json`: one `contract` scenario per endpoint and one `fix` scenario per
   observable CRITICAL or HIGH finding. Run `verify.py before`.
   - Contract with `ERROR`: fix the scenario or the start command and run again.
   - Fix that does `NOT reproduce`: either the scenario is badly written or the finding does not
     exist. Settle it before putting the finding in the report.
5. Read [references/report-template.md](references/report-template.md), write the report with the
   evidence from the scenarios and save it to `<work>/audit-report.md`.
6. **Stop.** Your final message contains the Phase 1 block and the **whole report, copied from
   `audit-report.md`, with every finding**. Do not summarize it or replace it with a list: it is
   what the user reads to decide whether to authorize. On the last line, exactly:

   ```
   Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
   ```

   End the turn there and wait. Do not start Phase 3 in the same response. Continue only on an
   affirmative answer from the user (`y`, `yes`, `s`, `sim`). If the answer is no, say where the
   report is and stop.

## Phase 3: refactoring

Only after the confirmation.

1. **Way back.** Run `git status --porcelain -- .` in the project. If a tracked file has
   uncommitted changes, tell the user and ask before going on.
2. Read [references/mvc-architecture.md](references/mvc-architecture.md) and
   [references/refactoring-playbook.md](references/refactoring-playbook.md).
3. Show the target structure and where each new file comes from. Then refactor, in the playbook's
   order. Update the project README (how to run, variables, how to get the token if there is one
   now) and create `.env.example`.
4. Update `scenarios.json`: the `after` command of `start`, authentication headers, and a `changes`
   entry for each intended change, with the finding in `reason`. `start.after` is the command
   documented in the README and `env.after` stays **empty**: if the application needs a variable to
   start, the refactoring is wrong.
5. Run `verify.py after`.
   - Exited with 0: go on.
   - Exited with 2: read the failures, fix the **code** and run again. If it still fails after 3
     attempts, stop, show the failures and ask how to proceed.
6. Run `scan.py` on the new code. Whatever is left is fixed or explained.
7. Print the result and save it to `<work>/refactor-report.md`:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<real file tree>

## Validation
  ✓ Application boots without errors (<command>)
  ✓ All endpoints respond correctly (<n>/<n> contract scenarios)
  ✓ Findings fixed and proven (<n>/<n> fix scenarios)
  ✓ Zero anti-patterns remaining | ⚠ <n> signals remaining: <explanation>

## Behavior changes
- <what the API client will notice> (<finding>)

## How to run
<commands and variables>
================================
```

The titles of this block are the delivery format: copy them as they are, in English. The text
inside `<>` and the explanations go in the user's language.

Use `✓` only for what was verified. Anything that failed or was not run shows up with `✗` and the
reason.
