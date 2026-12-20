# Set clear expectations after a form

[Field guide index](../../README.md) · [Website & intake](README.md) · 04/50

Tell the customer the request arrived and whether it is a request or a confirmed appointment.

## Put it into practice

1. Show a readable success message only after the backend accepts the submission.
2. Include service hours and a realistic callback window.
3. Send an email copy when configured.
4. Give a clear fallback if delivery fails.

## What it looks like

“We got your request. This is not a booking yet. Our office will call during business hours to confirm a time.”

*These examples illustrate the process. They do not report client results or provide legal advice.*

## Check it works

Disconnect the test destination briefly in a sandbox and ensure failures do not show a false success.

**Watch for:** A proposed arrival time is not a confirmed visit.

**Related:** [Audit intake on a phone in 15 minutes](../01-intake/intake-quality-assurance.md).

## Primary references

- [W3C: Labeling Controls](https://www.w3.org/WAI/tutorials/forms/labels/)
