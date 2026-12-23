# Cloud Recovery Agent

When should an incident workflow pause, retry or escalate? This SQLite simulation records approval checkpoints, backup decisions and recovery outcomes without touching a live server.

[Interactive examples](https://yanamalacharantejreddysportfoliosite.netlify.app/cloud-recovery-agent.html) · [Source](app.py) · [Tests](test_app.py) · [All outputs](examples.json)

## Run locally

Python 3.11 and its standard library are sufficient for the default demo. Run from this directory.

~~~sh
python demo.py --case "Approved recovery"
python demo.py
python -m unittest -v
~~~

Alternatively run `docker compose run --rm --build demo`. The container runs the tests during build and the example command runs without network access.

## Decision flow

~~~mermaid
flowchart LR
  Ticket --> Health
  Health -->|Unhealthy| Approval
  Approval -->|Approved| Backup
  Backup --> Reboot --> Verify
  Verify --> Recovered
  Verify --> Escalation
~~~

## Example output

~~~json
{
  "checkpoint": "pending",
  "state": "recovered",
  "trace": [
    "Checked demo-03",
    "Awaiting operator approval",
    "Operator approved",
    "snapshot",
    "reboot",
    "verify"
  ],
  "same_on_retry": true,
  "operations": 3
}
~~~

## Design and limits

The same ticket and plan can be submitted again. A SQLite transaction serialises updates and a unique operation key prevents duplicate simulated actions. Changing the host on a retry raises an error. Backups older than 24 hours trigger a snapshot. An approval flag models a decision and does not authenticate an operator. The demo uses a fresh in-memory database for each case. Real cloud calls would also need provider-side idempotency and reconciliation.

## Reproducibility

The suite contains 7 tests. Regenerate the scenario outputs with `python demo.py` and compare with [examples.json](examples.json). These are independent learning examples using fictional data. No employer code, client data or production credentials are required.
