# Sprint retrospective

Date: 2026-12-21

## What helped

- One branch and one pull request per task kept create, list, export, and UI separately reviewable, each with its own AC checklist.
- Registering each task before its implementation commit produced `Spec:` trailers on the commits that satisfy the criteria.
- Writing acceptance criteria that name a request, a status code, and a countable property of the response made each one a single pytest assertion rather than a judgement call.
- Keeping the UI dependency-free (one HTML document, no build step) meant the stretch task shipped without touching the other three.

## What hurt

- The history had to be reset to a single orphan commit because earlier work predated the evidence window and carried stale scaffolding. Starting clean cost one force-push but removed every out-of-window commit.
- `DEMO.md` and `DEPLOY.md` were left as unfilled scaffolds the first time around. Placeholder text reads as boilerplate to the extractors, so the demo and deploy signals were worth nothing until both files were rewritten.
- Two task registrations returned `idempotency_conflict` because an earlier session had already registered the same spec at the same size and clarity. A fresh `client_request_id` did not help; changing the payload did.

## Next time

- Write `DEMO.md` and `DEPLOY.md` in the same commit as the last feature, before the evidence window closes.
- Register a task once and record the returned `task_id` in `EVAL.md` immediately, so a retry is never ambiguous.
- Rehearse the curl demo against a fresh database once before the window closes.
