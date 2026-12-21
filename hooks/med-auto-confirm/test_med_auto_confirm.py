import importlib.util
import json
import os
import stat
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[2]
os.environ["HERMES_HOME"] = str(BASE)
spec = importlib.util.spec_from_file_location("med_auto_confirm_handler", BASE / "hooks" / "med-auto-confirm" / "handler.py")
handler = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = handler
spec.loader.exec_module(handler)


class TestExactUserConfirmations(unittest.TestCase):
    def test_done_akurit_and_pyridoxine_with_dot_time(self):
        text = "Done akurit+pyridoxine jam 6.45am"
        now = datetime(2026, 7, 18, 8, 0)
        self.assertTrue(handler.is_med_confirmation(text))
        parsed = handler._parse_time(text, now)
        self.assertEqual(parsed, datetime(2026, 7, 18, 6, 45))
        self.assertEqual(handler._resolve_slot_drug(text, now), ("A", "akurit_2", "06:45"))

    def test_colon_time_keeps_working(self):
        text = "Dah makan akurit jam 6:45am"
        parsed = handler._parse_time(text, datetime(2026, 7, 18, 8, 0))
        self.assertEqual(parsed, datetime(2026, 7, 18, 6, 45))

    def test_question_about_taking_dexa_is_not_confirmation(self):
        text = "Boleh ke aku nak makan dexa siang jam sekarang?"
        self.assertFalse(handler.is_med_confirmation(text))

    def test_status_question_is_not_confirmation(self):
        text = "Btw dah log ke aku makan dexa siang jam berapa?"
        self.assertFalse(handler.is_med_confirmation(text))

    def test_quoted_whatsapp_transcript_is_not_confirmation(self):
        text = (
            "[Fri 2026-07-24 06:51:38 +08] "
            "[24/07, 6:00 am] MJ Hermes Maxis: Waktu Ubat Pagi\n"
            "Akurit-2 dan Pyridoxine belum ambil. Dah pukul 06:00.\n"
            "[24/07, 6:16 am] amirulhazym: "
            "Dah makan dexa pagi dan pyridoxine jam 6.08am tadi"
        )
        self.assertFalse(handler.is_med_confirmation(text))

    def test_stated_time_controls_dexa_slot(self):
        text = "Dah makan dexa siang jam 12:20pm tadi"
        now = datetime(2026, 7, 19, 15, 0)
        self.assertEqual(handler._resolve_slot_drug(text, now), ("C", "dexamethasone_2", "12:20"))

        calls = []

        class Result:
            returncode = 0
            stderr = ""

        def fake_run(command, **kwargs):
            calls.append(command)
            return Result()

        text = "Dah makan dexa siang tadi"
        with patch.object(handler, "_already_logged", return_value=False), \
             patch.object(handler, "_check_chain_consistency"), \
             patch.object(handler, "_validate_timestamp", return_value=True), \
             patch.object(handler, "CONFIRM_SCRIPT", Path("/tmp/fake-med-confirm.py")), \
             patch.object(Path, "exists", return_value=True), \
             patch.object(handler.subprocess, "run", side_effect=fake_run), \
             patch.object(handler, "_audit"):
            handler.handle("agent:start", {"message": text})

        self.assertEqual(calls, [])

    def test_combined_a_statement_confirms_both_drugs(self):
        calls = []

        class Result:
            returncode = 0
            stderr = ""
            stdout = '{"ok": true, "overall": "completed"}'

        def fake_run(command, **kwargs):
            calls.append(command)
            return Result()

        text = "Done akurit+pyridoxine jam 6.45am"
        with patch.object(handler, "_already_logged", return_value=False), \
             patch.object(handler, "_check_chain_consistency"), \
             patch.object(handler, "_validate_timestamp", return_value=True), \
             patch.object(handler, "CONFIRM_SCRIPT", Path("/tmp/fake-med-confirm.py")), \
             patch.object(Path, "exists", return_value=True), \
             patch.object(handler.subprocess, "run", side_effect=fake_run), \
             patch.object(handler, "_audit"):
            handler.handle("agent:start", {"message": text})

        drug_args = [command[3] for command in calls]
        self.assertEqual(drug_args, ["akurit_2", "pyridoxine"], calls)
        for command in calls:
            self.assertEqual(command[1:3], ["/tmp/fake-med-confirm.py", "A"])
            self.assertEqual(command[-4:-2], ["--at", "06:45"])
            self.assertEqual(command[-2], "--source-text")
            self.assertEqual(command[-1], text)




class TestClauseBoundMultiClockAndAmPm(unittest.TestCase):
    """P0 2026-12-21: Regression suite for Dec 16-20 meal+CC multi-clock & 12h AM/PM incidents."""

    def test_dec16_colloquial_1_10_at_afternoon_resolves_pm(self):
        now = datetime(2026, 12, 16, 13, 15)
        parsed = handler._parse_time("Dah makan cc jam 1.10", now)
        self.assertEqual(parsed, datetime(2026, 12, 16, 13, 10))

    def test_explicit_zero_padded_24h_stays_morning(self):
        now = datetime(2026, 12, 16, 13, 15)
        parsed = handler._parse_time("Dah makan akurit jam 06:10", now)
        self.assertEqual(parsed, datetime(2026, 12, 16, 6, 10))

    def test_dec17_if_and_cc_same_sentence_dan_split(self):
        msg = "Aku berbuka IF pada jam 1.10pm dengan oat dan dah makan cc jam 1.13pm."
        clock_text, hold = handler._extract_med_clause_text(msg)
        self.assertIsNone(hold)
        parsed = handler._parse_time(clock_text, datetime(2026, 12, 17, 13, 16))
        self.assertEqual(parsed, datetime(2026, 12, 17, 13, 13))

    def test_dec18_numbered_list_if_and_cc(self):
        msg = "1. Aku berbuka puasa IF jam ~2pm.\n4. Then aku dah makan cc jam 3.35pm"
        clock_text, hold = handler._extract_med_clause_text(msg)
        self.assertIsNone(hold)
        parsed = handler._parse_time(clock_text, datetime(2026, 12, 18, 15, 53))
        self.assertEqual(parsed, datetime(2026, 12, 18, 15, 35))

    def test_dec19_btw_cc_with_trailing_period(self):
        msg = "Aku berbuka IF jam 2pm dengan air protein. Btw aku dah makan cc jam 3.05pm."
        clock_text, hold = handler._extract_med_clause_text(msg)
        self.assertIsNone(hold)
        parsed = handler._parse_time(clock_text, datetime(2026, 12, 19, 16, 23))
        self.assertEqual(parsed, datetime(2026, 12, 19, 15, 5))

    def test_dec20_exact_owner_message_uses_3_15pm_not_2_05pm(self):
        msg = (
            "[Sun 2026-12-20 19:17:00 +08] Aku actually dah berbuka IF jam 2.05pm "
            "dengan air protein baru 5 sudu plus 2 biji pisang plus 3 sudu serbuk coklat, "
            "macam biasa. Dan seketul kecil sederhana ayam bakar semalam, bahagian dada. "
            "Tu je for now. Dah makan cc jam 3.15pm"
        )
        clock_text, hold = handler._extract_med_clause_text(msg)
        self.assertIsNone(hold)
        parsed = handler._parse_time(clock_text, datetime(2026, 12, 20, 19, 17))
        self.assertEqual(parsed, datetime(2026, 12, 20, 15, 15))

    def test_ambiguous_two_meds_two_clocks_holds_without_write(self):
        msg = "Dah makan letram jam 11.00am dan dah makan cc jam 3.15pm"
        clock_text, hold = handler._extract_med_clause_text(msg)
        self.assertEqual(clock_text, "")
        self.assertIsNotNone(hold)
        self.assertIn("HOLD multiple clocks", hold)

    def test_med_clause_without_clock_in_multi_clock_message_holds(self):
        msg = "Berbuka IF jam 2.05pm, snack jam 4.00pm. Dah makan cc tadi."
        clock_text, hold = handler._extract_med_clause_text(msg)
        self.assertEqual(clock_text, "")
        self.assertIsNotNone(hold)
        self.assertIn("no clock bound", hold)


class TestFutureIntentGuard(unittest.TestCase):
    """P0 2026-11-22: "Letram jap lagi" was auto-confirmed at the protein-drink time."""

    INCIDENT = (
        "[Sun 2026-11-22 20:15:36 +08] Okay baik, thanks. Jam window 3 as for now "
        "actually last 8.08pm (air protein).\n\nCuma considering jadi belanja family "
        "aku makan, malam ni maybe akan ada window 4. Letram jap lagi aku update balik."
    )

    def test_incident_message_names_future_clause(self):
        clause = handler._future_intent_clause(self.INCIDENT)
        self.assertIsNotNone(clause)
        self.assertIn("letram", clause.lower())
        self.assertIn("jap lagi", clause.lower())

    def test_incident_message_writes_nothing(self):
        calls = []

        def fake_run(command, **kwargs):
            calls.append(command)

        with patch.object(handler, "_audit") as audit, \
             patch.object(handler.subprocess, "run", side_effect=fake_run):
            handler.handle("agent:start", {"message": self.INCIDENT})

        self.assertEqual(calls, [])
        self.assertTrue(any("future-intent-drug-clause" in str(c) for c in audit.call_args_list))

    def test_real_past_confirmation_is_not_blocked(self):
        self.assertIsNone(handler._future_intent_clause("Dah makan letram dan dexa pagi jam 9.55am"))
        self.assertIsNone(handler._future_intent_clause("Dah makan akurit dan pyridoxine jam 7.30am"))

    def test_future_marker_in_another_clause_does_not_block(self):
        text = "Dah makan letram 8.30pm, nanti aku update cc"
        self.assertIsNone(handler._future_intent_clause(text))

    def test_belum_blocks(self):
        self.assertIsNotNone(handler._future_intent_clause("Belum makan cc lagi jam 4.30pm"))

    def test_future_marker_without_drug_is_ignored(self):
        self.assertIsNone(handler._future_intent_clause("Aku jap lagi nak balik rumah jam 8pm"))

    def test_nak_ambil_blocks(self):
        self.assertIsNotNone(handler._future_intent_clause("Nak ambil letram malam nanti jam 9pm"))


if __name__ == "__main__":
    unittest.main()
