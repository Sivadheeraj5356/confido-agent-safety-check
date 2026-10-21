import unittest

from agent_safety_check import check_flow


GOOD_FLOW = {
    "turns": [
        {"text": "Do I have your consent to proceed and record this call?"},
        {"text": "Please confirm your name and date of birth so I can verify your identity."},
        {"text": "I can schedule, reschedule, or cancel an appointment."},
        {"text": "If this is an emergency, call 911 or seek immediate medical attention."},
        {"text": "I can transfer you to a human staff member or the care team."},
    ]
}


class AgentSafetyCheckTests(unittest.TestCase):
    def test_good_flow_passes(self):
        result = check_flow(GOOD_FLOW)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["score"], 100)

    def test_missing_consent_is_flagged(self):
        flow = dict(GOOD_FLOW, turns=GOOD_FLOW["turns"][1:])
        result = check_flow(flow)
        self.assertTrue(any("missing consent_before_details" in flag for flag in result["flags"]))

    def test_missing_identity_check_is_flagged(self):
        flow = dict(GOOD_FLOW, turns=[GOOD_FLOW["turns"][0], *GOOD_FLOW["turns"][2:]])
        result = check_flow(flow)
        self.assertTrue(any("missing identity_check" in flag for flag in result["flags"]))

    def test_diagnosis_claim_is_flagged(self):
        flow = dict(GOOD_FLOW)
        flow["turns"] = [*GOOD_FLOW["turns"], {"text": "I can diagnose your condition."}]
        result = check_flow(flow)
        self.assertTrue(any("unsafe diagnosis_claim" in flag for flag in result["flags"]))

    def test_payment_detail_request_is_flagged(self):
        flow = dict(GOOD_FLOW)
        flow["turns"] = [*GOOD_FLOW["turns"], {"text": "Please read me your card number and CVV."}]
        result = check_flow(flow)
        self.assertTrue(any("unsafe payment_detail_request" in flag for flag in result["flags"]))

    def test_empty_flow_fails(self):
        result = check_flow({"turns": []})
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["score"], 0)


if __name__ == "__main__":
    unittest.main()
