# Keeper Keyring. Copyright (C) 2026 Carol and Josh (jhdrummer3). AGPL-3.0-or-later.
import datetime
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

T = tempfile.mkdtemp()
os.environ["XDG_DATA_HOME"] = T + "/share"
os.environ["XDG_CONFIG_HOME"] = T + "/config"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import diary_core as core  # noqa: E402

D = datetime.date
START = D(2027, 1, 1)


class Pages(unittest.TestCase):
    def setUp(self):
        self.d = core.Diary(tempfile.mkdtemp() + "/diary.json")
        self.code = self.d.create("rose garden")

    def test_four_years(self):
        self.assertEqual(self.d.last_day, D(2030, 12, 31))
        self.assertEqual((self.d.last_day - self.d.first_day).days + 1, 1461)
        self.assertEqual(self.d.clamp(D(2020, 1, 1)), START)
        self.assertEqual(self.d.clamp(D(2040, 1, 1)), D(2030, 12, 31))

    def test_quotes(self):
        days = [START + datetime.timedelta(days=i) for i in range(1461)]
        for _, who in core.QUOTES:       # famous people only
            self.assertNotRegex(who.lower(), "proverb|unknown|blessing|^$")
        last = {}
        for i, d in enumerate(days):
            q = core.quote_for(d)
            self.assertTrue(q[0] and q[1])
            self.assertGreater(i - last.get(q, -999), 366)
            last[q] = i

    def test_lock(self):
        self.d.set_page(START, "My secret day")
        self.d.save()
        raw = open(self.d.path).read()
        self.assertNotIn("secret", raw)
        self.assertNotIn(core.clean_code(self.code), raw)
        self.assertEqual(os.stat(self.d.path).st_mode & 0o777, 0o600)
        e = core.Diary(self.d.path)
        with self.assertRaises(core.WrongPassword):
            e.unlock("wrong")
        self.assertIsNone(e.data)
        e.unlock("rose garden")
        self.assertEqual(e.page(START), "My secret day")

    def test_recovery_and_new_password(self):
        e = core.Diary(self.d.path)
        with self.assertRaises(core.WrongPassword):
            e.unlock("1" * 20, "recovery")
        e.unlock(self.code.replace(" ", "-"), "recovery")
        e.change_password("tulip")
        f = core.Diary(self.d.path)
        with self.assertRaises(core.WrongPassword):
            f.unlock("rose garden")
        f.unlock("tulip")
        f.unlock(self.code, "recovery")

    def test_damage(self):
        box = json.load(open(self.d.path))
        box["diary"] = box["diary"][:-8] + "AAAAAAA="
        json.dump(box, open(self.d.path, "w"))
        with self.assertRaises(core.DamagedDiary):
            core.Diary(self.d.path).unlock("rose garden")
        open(self.d.path, "w").write("nonsense")
        with self.assertRaises(core.DamagedDiary):
            core.Diary(self.d.path).unlock("rose garden")

    def test_find_and_empty(self):
        self.d.set_page(START, "Snow today")
        self.d.set_page(D(2027, 2, 1), "New year")
        self.assertEqual([x[0] for x in self.d.find()], [D(2027, 2, 1), START])
        self.assertEqual([x[0] for x in self.d.find("SNOW january")], [START])
        self.d.set_page(START, "  ")
        self.assertEqual(self.d.find("snow"), [])

    def test_diary_from_1_0(self):
        del self.d.data["books"]
        self.d.set_page(START, "Old page")
        self.d.save()
        e = core.Diary(self.d.path)
        e.unlock("rose garden")
        self.assertEqual((e.data["books"], e.page(START)), ([], "Old page"))

    def test_books_finished(self):
        self.d.data["books"] = [{"finished": "2027-01-05"}, {"finished": "2028-01-05"}, {"finished": ""}]
        self.assertEqual(self.d.books_finished_in(2027), 1)

    def test_birthdays_on(self):
        self.d.data["birthdays"] = [{"name": "Ann", "month": 2, "day": 29, "year": 2000}]
        self.assertEqual(self.d.birthdays_on(D(2027, 2, 28)), ["Today is Ann's birthday, turning 27."])
        self.assertEqual(self.d.birthdays_on(D(2028, 2, 28)), [])
        self.assertEqual(len(self.d.birthdays_on(D(2028, 2, 29))), 1)


class TalkingCalendar(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp()
        p = mock.patch.dict(os.environ, {"XDG_DATA_HOME": self.t})
        p.start()
        self.addCleanup(p.stop)
        os.makedirs(core.tc_folder() + "/players/Mary_Ann")
        open(core.tc_folder() + "/players.txt", "w").write("# x\nMary Ann\t\nBob\tabc\n")
        open(core.tc_folder() + "/last-player.txt", "w").write("Mary Ann")
        self.path = core.tc_reminders_path("Mary Ann")
        self.mine = "7\t2026-12-30\t09:00\tonce\t0\t0\t0\tDentist\n"
        open(self.path, "w").write(core.TC_HEADER + self.mine)

    def entry(self, **k):
        b = {"name": "Joe", "month": 3, "day": 5, "year": 0, "warn": "both", **k}
        return core.tc_entry(b, core.tc_person({}), START)

    def rows(self):
        return [l.rstrip("\n").split("\t") for l in open(self.path) if not l.startswith("#")]

    def test_add_change_remove(self):
        a = self.entry()
        self.assertTrue(core.tc_change(None, a))
        self.assertTrue(core.tc_change(None, a))        # twice is still once
        self.assertEqual([r[1:] for r in self.rows()[1:]], [["2027-03-05", "allday", "yearly", "1440", "0", "0", "Joe's birthday"],
                                           ["2027-03-05", "allday", "yearly", "0", "0", "0", "Joe's birthday"]])
        self.assertEqual(len({r[0] for r in self.rows()}), 3)
        b = self.entry(day=6, warn="day", year=1960)
        core.tc_change(a, b)
        self.assertEqual([r[1:] for r in self.rows()[1:]], [["2027-03-06", "allday", "yearly", "0", "0", "0", "Joe's birthday, born 1960"]])
        core.tc_change(b, None)
        self.assertEqual(open(self.path).read(), core.TC_HEADER + self.mine)

    def test_waits_while_open(self):
        n = datetime.datetime.now()
        beat = (n.date() - D(1970, 1, 1)).days * 1440 + n.hour * 60 + n.minute
        run = core.tc_folder() + "/running.txt"
        open(run, "w").write("%d\n" % beat)
        self.assertFalse(core.tc_change(None, self.entry()))
        self.assertEqual(len(self.rows()), 1)
        os.remove(run)
        self.assertTrue(core.tc_run_queue())
        self.assertEqual(len(self.rows()), 3)
        self.assertFalse(os.path.exists(core.tc_queue_path()))

    def test_february_29(self):
        self.assertEqual(self.entry(month=2, day=29)["date"], "2024-02-29")

    def test_nobody_signed_in(self):
        for f in ("players.txt", "last-player.txt"):
            os.remove(core.tc_folder() + "/" + f)
        core.tc_change(None, self.entry())
        self.assertIn("Joe's birthday", open(core.tc_folder() + "/reminders.txt").read())


class Reminder(unittest.TestCase):
    def test_timer(self):
        with mock.patch.object(core.subprocess, "run") as run:
            run.return_value.returncode = 0
            self.assertTrue(core.set_reminder({"reminder": True, "hour": 19, "minute": 5}))
            text = open(T + "/config/systemd/user/daily-diary-reminder.timer").read()
            self.assertIn("OnCalendar=*-*-* 19:05:00", text)
            core.set_reminder({"reminder": False, "hour": 19, "minute": 5})
            self.assertIn("disable", run.call_args[0][0])

    def test_bad_settings_file(self):
        core.write_file(core.settings_path(), '{"hour": "x", "size": 2}')
        s = core.load_settings()
        self.assertEqual((s["hour"], s["size"]), (20, 2))


class Sounds(unittest.TestCase):
    def test_sounds(self):
        import wave
        for name in ("welcome", "reminder"):
            with wave.open(os.path.join(core.SHARE, "sounds", name + ".wav")) as w:
                self.assertEqual((w.getsampwidth(), w.getframerate(), w.getnchannels()), (3, 48000, 2))
                self.assertLess(w.getnframes() / 48000, 14)     # play() goes on by itself after 15 seconds


unittest.main()
