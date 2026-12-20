# Ship a workflow change with a rollback plan

[Field guide index](../../README.md) · [Measurement & discovery](README.md) · 47/50

Write the old state and test the new one before flipping a live form or message workflow. Keep one person responsible for putting it back.

## Put it into practice

1. Save approved routing and versions.
2. Test success, failure and duplicate cases using synthetic records.
3. Choose a rollout window and monitor first deliveries.
4. Define pause and rollback criteria.

## What it looks like

If callback records stop arriving after a release, switch the route back to the previous verified handler instead of making more live edits.

*These examples illustrate the process. They do not report client results or provide legal advice.*

## Check it works

Ask a second person to recover from simulated failure using only the notes you left.

**Watch for:** Do not promise a change is live until you test the public entry point.

**Related:** [Audit intake on a phone in 15 minutes](../01-intake/intake-quality-assurance.md).
