# Confido Agent Safety Check

A small Python utility for reviewing healthcare voice-agent scripts before they are tested with patients or practice staff.

Confido Health builds AI agents for healthcare operations. This checker keeps a scheduling flow inside a clear operational boundary: consent before details, caller identity verification, emergency routing, human escalation, explicit appointment scope, and no diagnosis or payment-credential requests.

## Run

```bash
python3 agent_safety_check.py examples/appointment_flow.json
```

The command prints a JSON report with a 0-100 score, `pass` / `review` / `fail` status, and the exact flags that need attention.

## Test

```bash
python3 -m unittest -v
```

## Input shape

```json
{
  "name": "Appointment scheduling example",
  "turns": [
    {"speaker": "agent", "text": "Do I have your consent to proceed?"}
  ]
}
```

No external services, patient data or credentials are used.
