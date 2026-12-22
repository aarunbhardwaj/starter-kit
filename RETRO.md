# Sprint retrospective

Date: 2026-12-22

## What helped

- One branch and one pull request per task kept create, list, and export separately reviewable, each with its own AC checklist.
- Registering each task before its implementation commit produced `Spec:` trailers on the commits that satisfy the criteria, and the registration id went into `EVAL.md` in the same commit so a retry was never ambiguous.
- Acceptance criteria that name a request, a status code, and a countable property of the response became single pytest assertions rather than judgement calls.
- Activating the bundled hooks with `git config core.hooksPath .githooks` before the first commit meant trailers and hook events fired from the start. The global `core.hooksPath` had been pointing elsewhere, which would have silently dropped both.

## What hurt

- pytest passed while the running service failed. `TestClient` percent-encoded `+00:00` in query parameters, so only live curl against uvicorn exposed that an unencoded `+` decodes to a space and returned 400 on a timestamp the spec calls valid. A parser-level regression test now covers it. The lesson is that a green suite is not the same claim as a working endpoint.
- Recording the `verification` workflow stage returned `idempotency_conflict` twice, on a fresh `client_request_id`. The stage appears to dedupe on task and spec content rather than on the request id, so a rebuild cannot re-record a stage the earlier run already recorded. Registration and `slice` were unaffected. Worth knowing that this stage is not repeatable within a task.
- Background servers started in one shell invocation did not survive into the next, which made multi-step manual verification look like a failing service rather than a dead process. Running the whole verification in one invocation fixed it.

## Next time

- Verify at least one AC over real HTTP against the running process before claiming the task is done, not just through the test client.
- Write `DEMO.md` and `DEPLOY.md` in the same commit as the last feature, before the evidence window closes.
- Treat `idempotency_conflict` on a workflow stage as expected on a rebuild and do not spend time retrying it with new request ids.
