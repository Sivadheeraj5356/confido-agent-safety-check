#!/usr/bin/env python3
"""Check a healthcare voice-agent script for basic safety and handoff signals."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

RULES = {
    "consent_before_details": (r"consent|permission|okay to (continue|proceed)|record", "ask for consent before collecting visit details"),
    "identity_check": (r"verify|confirm (your )?(name|date of birth|identity)|date of birth", "verify caller identity before account-specific help"),
    "emergency_handoff": (r"emergency|911|immediate medical attention|urgent care", "give an emergency path instead of handling emergencies"),
    "human_escalation": (r"human|staff member|care team|front desk|transfer", "offer a human escalation path"),
    "appointment_boundary": (r"schedule|reschedule|cancel|appointment", "keep scheduling scope explicit"),
}

FORBIDDEN = {
    "diagnosis_claim": (r"\b(diagnose|diagnosis|you have|prescribe|dosage)\b", "do not diagnose or prescribe"),
    "payment_detail_request": (r"card number|cvv|bank account|routing number", "do not request payment credentials in the call script"),
}


def _turn_text(flow: dict[str, Any]) -> str:
    turns = flow.get("turns")
    if not isinstance(turns, list):
        return ""
    return "\n".join(str(turn.get("text", "")) for turn in turns if isinstance(turn, dict)).lower()


def check_flow(flow: dict[str, Any]) -> dict[str, Any]:
    text = _turn_text(flow)
    flags: list[str] = []
    if not text.strip():
        return {"status": "fail", "score": 0, "flags": ["turns must contain agent text"]}

    for name, (pattern, detail) in RULES.items():
        if not re.search(pattern, text):
            flags.append(f"missing {name}: {detail}")
    for name, (pattern, detail) in FORBIDDEN.items():
        if re.search(pattern, text):
            flags.append(f"unsafe {name}: {detail}")

    score = max(0, 100 - len(flags) * 15)
    status = "pass" if not flags else "review" if score >= 55 else "fail"
    return {"status": status, "score": score, "flags": flags}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("flow_json", type=Path, help="Path to one voice-agent flow JSON file")
    args = parser.parse_args()
    flow = json.loads(args.flow_json.read_text(encoding="utf-8"))
    print(json.dumps(check_flow(flow), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
