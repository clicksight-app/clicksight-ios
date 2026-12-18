# Review guide for clicksight-ios

Check consent before capture, redaction of personal data, offline queues and duplicate events after retries.

Read the trusted base branch guide. Inspect the diff independently of the author’s summary. Look for data loss, permission changes, exposed credentials and weakened tests. Check that failures are observable and reversible. Reproduce findings and cite the file, impact and missing test. Turn recurring defects into regression tests.

Run the commands in the agent checks workflow from a clean checkout. Record the result, any skipped checks, remaining risk and rollback steps. A failed or missing check needs investigation before merge. Never supply production credentials to a pull request.
