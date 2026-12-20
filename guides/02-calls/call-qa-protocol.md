# Test business phone changes before going live

[Field guide index](../../README.md) · [Phone & dispatch](README.md) · 20/50

Use a small QA matrix covering real success and failure routes before inviting customers into a new phone flow.

## Put it into practice

1. Write business-hours and after-hours cases.
2. Add busy, no answer, blocked caller ID and callback cases.
3. Verify transcript or voicemail storage if in scope.
4. Record owner, expected and actual for every case.

## What it looks like

Expected: one missed-call callback and no SMS. Actual: two callbacks because the CRM and phone tool both fired. Choose one task trigger.

*These examples illustrate the process. They do not report client results or provide legal advice.*

## Check it works

Ask a second team member to repeat the highest-risk case after release.

**Watch for:** Do not test by dialing real customer numbers without authorization.

**Related:** [Ship a workflow change with a rollback plan](../05-measurement/safe-change-checklist.md).
