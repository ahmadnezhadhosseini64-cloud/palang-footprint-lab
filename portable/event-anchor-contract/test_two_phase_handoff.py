import unittest
from datetime import datetime
from two_phase_handoff import SCHEDULE, simulate_two_phases


class TwoPhaseHandoffSimulationTests(unittest.TestCase):
    def test_next_two_tehran_slots_are_c_then_a(self):
        self.assertEqual(SCHEDULE["C"].isoformat(), "2026-12-12T22:59:00+03:30")
        self.assertEqual(SCHEDULE["A"].isoformat(), "2026-12-13T00:01:00+03:30")
        self.assertEqual(SCHEDULE["B"].isoformat(), "2026-12-13T06:00:00+03:30")

    def test_owner_shifted_cycle_keeps_c_then_a_then_b_with_independent_targets(self):
        c, a, b = SCHEDULE["C"], SCHEDULE["A"], SCHEDULE["B"]
        self.assertLess(c, a)
        self.assertLess(a, b)
        self.assertEqual((a - c).total_seconds(), 62 * 60)
        self.assertEqual((b - a).total_seconds(), 5 * 60 * 60 + 59 * 60)

    def test_c_holds_when_private_b_is_not_verified(self):
        result = simulate_two_phases(b_status="NOT_VERIFIED")
        self.assertEqual(result["phases"]["C"]["decision"], "HOLD")
        self.assertEqual(result["phases"]["C"]["quota_count"], 0)

    def test_c_holds_when_b_has_less_than_sixty_minutes(self):
        result = simulate_two_phases(
            b_status="VERIFIED_EXECUTION",
            b_completed_at_utc="2026-12-12T19:00:00Z",
        )
        self.assertEqual(result["phases"]["C"]["decision"], "HOLD")

    def test_c_eligible_in_simulation_only_after_verified_b_sixty_minutes(self):
        result = simulate_two_phases(
            b_status="VERIFIED_EXECUTION",
            b_completed_at_utc="2026-12-12T18:29:00Z",
        )
        self.assertEqual(
            result["phases"]["C"]["decision"], "ELIGIBLE_IN_SIMULATION_ONLY"
        )
        self.assertFalse(result["phases"]["C"]["production_execution"])

    def test_a_consumes_the_exact_c_receipt(self):
        result = simulate_two_phases()
        c_receipt = result["phases"]["C"]["events"][-1]
        self.assertEqual(
            result["phases"]["A"]["consumed_parent_event_id"],
            c_receipt["event_id"],
        )

    def test_a_holds_when_c_receipt_missing(self):
        result = simulate_two_phases(c_receipt_available=False)
        self.assertEqual(
            result["phases"]["A"]["decision"], "HOLD_MISSING_C_RECEIPT"
        )

    def test_a_prepares_b_without_claiming_or_consuming_compensation(self):
        result = simulate_two_phases()
        self.assertEqual(result["phases"]["A"]["decision"], "PREPARED_FOR_B")
        self.assertEqual(result["compensation"]["claimable_for"], "A_ONLY")
        self.assertFalse(result["compensation"]["claimed"])
        self.assertEqual(result["compensation"]["state"], "OPEN")
        self.assertEqual(result["compensation"]["quota_count"], 0)

    def test_each_simulated_event_has_its_own_id_and_time(self):
        result = simulate_two_phases()
        events = result["phases"]["C"]["events"] + result["phases"]["A"]["events"]
        self.assertEqual(len({e["event_id"] for e in events}), len(events))
        self.assertEqual(len({e["occurred_at_utc"] for e in events}), len(events))
        self.assertTrue(all(e["simulation_only"] for e in events))

    def test_event_parent_time_is_later_and_ids_are_chained(self):
        result = simulate_two_phases()
        c_in, c_out, c_receipt = result["phases"]["C"]["events"]
        a_in, a_out, a_receipt = result["phases"]["A"]["events"]
        self.assertEqual(c_out["parent_event_id"], c_in["event_id"])
        self.assertEqual(c_receipt["parent_event_id"], c_out["event_id"])
        self.assertEqual(a_in["parent_event_id"], c_receipt["event_id"])
        self.assertEqual(a_out["parent_event_id"], a_in["event_id"])
        self.assertEqual(a_receipt["parent_event_id"], a_out["event_id"])
        for parent, child in zip(
            [c_in, c_out, a_in, a_out],
            [c_out, c_receipt, a_out, a_receipt],
        ):
            self.assertLess(
                datetime.fromisoformat(parent["occurred_at_utc"].replace("Z","+00:00")),
                datetime.fromisoformat(child["occurred_at_utc"].replace("Z","+00:00")),
            )

    def test_simulation_never_activates_gpr_or_delivery(self):
        result = simulate_two_phases()
        self.assertTrue(result["simulation_only"])
        self.assertEqual(result["gpr"], "OFF")
        self.assertEqual(result["delivery"], "NOT_EXECUTED")
        self.assertEqual(result["receiver_ack"], "NOT_VERIFIED")
        self.assertEqual(result["owner_ack"], "NOT_VERIFIED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
