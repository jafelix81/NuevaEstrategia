import unittest

import exchange_calendars as xcals

from research.phase716_form4_xnys_availability_clock import (
    audit_calendar,
    map_acceptance_to_xnys,
)

CAL = xcals.get_calendar("XNYS", start="2001-01-01", end="2027-12-31")


class Phase716Tests(unittest.TestCase):
    def test_calendar_matches_phase612_and_official_spot_checks(self):
        result = audit_calendar(CAL)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["session_count_2013_to_2026_11_24"], 3496)
        self.assertEqual(result["early_close_count_1300_et"], 29)
        self.assertTrue(all(result["checks"].values()))

    def test_premarket_acceptance_can_use_same_day_event_only_open(self):
        out = map_acceptance_to_xnys("2026-09-09T10:07:39Z", CAL)
        self.assertEqual(out["event_only_next_xnys_open_session"], "2026-09-09")
        self.assertEqual(out["event_only_next_xnys_open_at_utc"], "2026-09-09T13:30:00+00:00")
        self.assertEqual(out["first_completed_daily_bar_session"], "2026-09-09")
        self.assertEqual(out["daily_bar_signal_next_xnys_open_session"], "2026-09-10")

    def test_regular_hours_acceptance_waits_until_next_session_open(self):
        out = map_acceptance_to_xnys("2026-08-26T15:11:54Z", CAL)
        self.assertEqual(out["event_only_next_xnys_open_session"], "2026-08-27")
        self.assertEqual(out["first_completed_daily_bar_session"], "2026-08-26")
        self.assertEqual(out["daily_bar_signal_next_xnys_open_session"], "2026-08-27")
        self.assertTrue(out["daily_bar_signal_open_same_as_event_open"])

    def test_after_hours_acceptance_waits_for_next_session_then_next_daily_open(self):
        out = map_acceptance_to_xnys("2026-08-26T22:42:02Z", CAL)
        self.assertEqual(out["event_only_next_xnys_open_session"], "2026-08-27")
        self.assertEqual(out["first_completed_daily_bar_session"], "2026-08-27")
        self.assertEqual(out["daily_bar_signal_next_xnys_open_session"], "2026-08-28")
        self.assertFalse(out["daily_bar_signal_open_same_as_event_open"])

    def test_exact_open_is_not_treated_as_pre_open(self):
        out = map_acceptance_to_xnys("2026-08-26T13:30:00Z", CAL)
        self.assertEqual(out["event_only_next_xnys_open_session"], "2026-08-27")
        self.assertEqual(out["first_completed_daily_bar_session"], "2026-08-26")

    def test_exact_regular_close_is_not_treated_as_pre_close(self):
        out = map_acceptance_to_xnys("2026-08-26T20:00:00Z", CAL)
        self.assertEqual(out["first_completed_daily_bar_session"], "2026-08-27")
        self.assertEqual(out["daily_bar_signal_next_xnys_open_session"], "2026-08-28")

    def test_exact_early_close_uses_next_session_bar(self):
        out = map_acceptance_to_xnys("2026-11-27T18:00:00Z", CAL)
        self.assertEqual(out["first_completed_daily_bar_session"], "2026-11-30")
        self.assertEqual(out["first_completed_daily_bar_close_at_utc"], "2026-11-30T21:00:00+00:00")
        self.assertEqual(out["daily_bar_signal_next_xnys_open_session"], "2026-12-01")

    def test_exchange_holiday_uses_next_session(self):
        out = map_acceptance_to_xnys("2026-07-03T14:00:00Z", CAL)
        self.assertEqual(out["event_only_next_xnys_open_session"], "2026-07-06")
        self.assertEqual(out["first_completed_daily_bar_session"], "2026-07-06")

    def test_weekend_acceptance_uses_next_session(self):
        out = map_acceptance_to_xnys("2026-08-29T16:00:00Z", CAL)
        self.assertEqual(out["event_only_next_xnys_open_session"], "2026-08-31")
        self.assertEqual(out["daily_bar_signal_next_xnys_open_session"], "2026-09-01")

    def test_strict_session_logic_handles_dst(self):
        winter = map_acceptance_to_xnys("2026-02-27T13:00:00Z", CAL)
        summer = map_acceptance_to_xnys("2026-03-09T12:00:00Z", CAL)
        self.assertEqual(winter["event_only_next_xnys_open_at_utc"], "2026-02-27T14:30:00+00:00")
        self.assertEqual(summer["event_only_next_xnys_open_at_utc"], "2026-03-09T13:30:00+00:00")

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            map_acceptance_to_xnys("2026-08-26 11:11:54", CAL)

    def test_calendar_boundary_is_fail_closed(self):
        with self.assertRaises(ValueError):
            map_acceptance_to_xnys("2028-01-03T15:00:00Z", CAL)


if __name__ == "__main__":
    unittest.main()
