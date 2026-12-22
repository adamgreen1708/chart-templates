#!/usr/bin/env python3
"""Offline unit tests: provider conversion never invents an unplayed score."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "archive/projects/2026-11-epl-2627-unfolded/scripts"))
from football_data_org import convert_payload, club_name, check_overdue_fixtures, TransientSourceError
from datetime import datetime, timezone
from unittest.mock import patch
import build_data

def fixture(status="FINISHED", hg=2, ag=1):
    return dict(id=1234, status=status, season={"startDate":"2026-08-21"},
                competition={"code":"PL"}, utcDate="2026-08-21T19:00:00Z",
                homeTeam={"name":"Manchester City FC", "shortName":"Man City"},
                awayTeam={"name":"Coventry City FC", "shortName":"Coventry"},
                score={"fullTime":{"home":hg,"away":ag},
                       "winner":"HOME_TEAM" if hg>ag else "AWAY_TEAM" if ag>hg else "DRAW"})
def payload(*matches):
    return {"competition":{"code":"PL"}, "matches":list(matches)}

class ProviderTests(unittest.TestCase):
    def test_aliases_all_twenty(self):
        from football_data_org import ALIASES
        self.assertEqual(len(ALIASES), 20)
        for name, names in ALIASES.items():
            for candidate in names:
                self.assertEqual(club_name({"name":candidate}), name)
    def test_only_finished_and_correct_local_time(self):
        future = fixture("TIMED")
        future["id"] = 1235
        csv_text = convert_payload(payload(fixture(), future))
        self.assertIn("21/08/2026,20:00,Man City,Coventry,2,1,H", csv_text)
        self.assertEqual(csv_text.count("\n"), 2)
    def test_finished_requires_score(self):
        match = fixture()
        match["score"]["fullTime"]["home"] = None
        with self.assertRaises(ValueError):
            convert_payload(payload(match))
    def test_score_winner_must_agree(self):
        match = fixture()
        match["score"]["winner"]="AWAY_TEAM"
        with self.assertRaises(ValueError):
            convert_payload(payload(match))
    def test_refuse_wrong_season_or_league(self):
        match = fixture()
        match["season"]["startDate"]="2025-08-15"
        with self.assertRaises(ValueError):
            convert_payload(payload(match))
        match["season"]["startDate"]="2026-08-21"
        with self.assertRaises(ValueError):
            convert_payload({"competition":{"code":"CL"},"matches":[match]})
    def test_refuse_duplicated_ids_and_unsupported_teams(self):
        match=fixture()
        with self.assertRaises(ValueError):
            convert_payload(payload(match, copy.deepcopy(match)))
        match["homeTeam"]={"name":"Unknown United"}
        with self.assertRaises(ValueError):
            convert_payload(payload(match))
    def test_draw(self):
        text=convert_payload(payload(fixture(hg=0,ag=0)))
        self.assertIn(",0,0,D\n",text)

class ReliabilityTests(unittest.TestCase):
    def test_overdue_timed_fixture_and_postponement(self):
        match = fixture("TIMED")
        now = datetime(2026, 8, 23, tzinfo=timezone.utc)
        with self.assertRaises(TransientSourceError):
            check_overdue_fixtures(payload(match), now)
        match["status"] = "POSTPONED"
        check_overdue_fixtures(payload(match), now)
        match["status"] = "TIMED"
        check_overdue_fixtures(payload(match), datetime(2026, 8, 22, tzinfo=timezone.utc))

    def test_retry_against_actual_baseline(self):
        old = build_data.validate(build_data.INPUT.read_text(encoding="utf-8-sig"))
        missing = old[:-1]
        fetch = unittest.mock.Mock(side_effect=["stale", "fresh"])
        sleep = unittest.mock.Mock()
        with patch.object(build_data, "validate", side_effect=[missing, old]):
            self.assertEqual(build_data.checked_provider_snapshot(old, fetch, sleep), old)
        self.assertEqual(fetch.call_count, 2)
        sleep.assert_called_once_with(15)

    def test_exhausted_missing_baseline_fails_closed(self):
        old = build_data.validate(build_data.INPUT.read_text(encoding="utf-8-sig"))
        fetch = unittest.mock.Mock(return_value="stale")
        sleep = unittest.mock.Mock()
        with patch.object(build_data, "validate", return_value=old[:-1]):
            with self.assertRaisesRegex(RuntimeError, "recovery exhausted"):
                build_data.checked_provider_snapshot(old, fetch, sleep)
        self.assertEqual(fetch.call_count, 4)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [15, 30, 60])

    def test_revised_score_not_retried(self):
        old = build_data.validate(build_data.INPUT.read_text(encoding="utf-8-sig"))
        revised = copy.deepcopy(old)
        revised[0]["FTHG"] = str(int(revised[0]["FTHG"]) + 1)
        fetch = unittest.mock.Mock(return_value="revised")
        sleep = unittest.mock.Mock()
        with patch.object(build_data, "validate", return_value=revised):
            with self.assertRaisesRegex(ValueError, "Historical results changed"):
                build_data.checked_provider_snapshot(old, fetch, sleep)
        fetch.assert_called_once()
        sleep.assert_not_called()

    def test_transient_network_retry(self):
        old = build_data.validate(build_data.INPUT.read_text(encoding="utf-8-sig"))
        fetch = unittest.mock.Mock(side_effect=[TransientSourceError("network"), "fresh"])
        sleep = unittest.mock.Mock()
        with patch.object(build_data, "validate", return_value=old):
            self.assertEqual(build_data.checked_provider_snapshot(old, fetch, sleep), old)
        sleep.assert_called_once_with(15)


if __name__=="__main__":
    unittest.main()
