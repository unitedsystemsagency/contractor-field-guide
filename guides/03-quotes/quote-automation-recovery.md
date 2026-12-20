# Recover a stuck quote workflow

[Field guide index](../../README.md) · [Estimates & follow-up](README.md) · 29/50

Stop duplicates first, then identify which customers need a human response and which can safely resume. Start with a record of what already happened.

## Put it into practice

1. Pause the failing automation and preserve logs.
2. Identify affected records and sent messages.
3. Fix the trigger or data error in a test record.
4. Resume only unhandled actions after confirmation.

## What it looks like

If two systems claimed the same estimate, pick one system as sender and avoid replaying the other tool’s queue.

*These examples illustrate the process. They do not report client results or provide legal advice.*

## Check it works

Simulate one duplicate and one unsent action; both should get distinct recovery decisions.

**Watch for:** Do not bulk replay a queue without checking contacts, timing or prior sends.

**Related:** [Ship a workflow change with a rollback plan](../05-measurement/safe-change-checklist.md).
