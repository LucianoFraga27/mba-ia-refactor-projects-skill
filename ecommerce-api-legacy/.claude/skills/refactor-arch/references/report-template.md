# Audit report template (Phase 2)

The report has this structure on any stack. Titles and labels stay as below, in English; the prose
is written in the user's language.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <folder name>
Stack:   <language + framework version>
Files:   <N> analyzed | ~<lines> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <short title> (<catalog id>)
File: <file:line, file:line-line>
Description: <what the code does, concrete, in 1 or 2 sentences>
Impact: <what happens because of it>
Evidence: <scenario that was run and the observed result, or "confirmed by reading">
Recommendation: <concrete fix> (<playbook recipe>)

### [HIGH] ...

## Deprecated APIs
<usage, file:line and modern equivalent — or "No deprecated API usage found.">

## Phase 3 plan
- Target structure: <summarized tree>
- Behavior changes: <each change the API client will notice, with the finding that requires it>
- Out of scope: <what will not be done and why>

================================
Total: <N> findings
================================
```

Rules:

- Findings in order of severity: CRITICAL, HIGH, MEDIUM, LOW.
- Every finding has `File:` with lines checked against the code. No line, no finding.
- `Evidence:` is never speculation. Either you ran it and quote the result, or you read it and say so.
- `Total` matches the sum in `Summary` and the number of blocks in `Findings`.
- Secret, password or card values do not appear. Name the variable and the location.
- "Out of scope" never contains a CRITICAL or HIGH finding.
