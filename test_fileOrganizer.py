import json
import os
import tempfile
import unittest
from unittest import mock

import fileOrganizer


class OrganizerTests(unittest.TestCase):
    def setUp(self):
        # Use a temporary home folder so the tests never touch the real Desktop
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.desktop = os.path.join(temp.name, "Desktop")
        os.mkdir(self.desktop)
        patcher = mock.patch("os.path.expanduser", return_value=temp.name)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, *parts, text="x"):
        path = os.path.join(self.desktop, *parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def read(self, *parts):
        with open(os.path.join(self.desktop, *parts)) as f:
            return f.read()

    def exists(self, *parts):
        return os.path.exists(os.path.join(self.desktop, *parts))

    def test_duplicate_names_are_both_kept(self):
        self.write("Text files", "notes.txt", text="old")
        self.write("notes.txt", text="new")
        fileOrganizer.isit_mom()
        self.assertEqual(self.read("Text files", "notes.txt"), "old")
        self.assertEqual(self.read("Text files", "notes (1).txt"), "new")

    def test_uppercase_extensions_are_moved(self):
        self.write("PHOTO.JPG")
        fileOrganizer.isit_mom()
        self.assertTrue(self.exists("Images", "PHOTO.JPG"))

    def test_unknown_types_stay_put(self):
        self.write("report.xyz")
        fileOrganizer.isit_mom()
        self.assertTrue(self.exists("report.xyz"))

    def test_dry_run_changes_nothing(self):
        self.write("notes.txt")
        fileOrganizer.isit_mom(dry_run=True)
        self.assertEqual(os.listdir(self.desktop), ["notes.txt"])

    def test_can_organize_another_folder(self):
        self.write("Other", "song.mp3")
        fileOrganizer.isit_mom(os.path.join(self.desktop, "Other"))
        self.assertTrue(self.exists("Other", "Media", "song.mp3"))

    def test_moves_are_logged(self):
        self.write("notes.txt")
        fileOrganizer.isit_mom()
        self.assertEqual(json.loads(self.read("organizer_log.json")), [{
            "from": os.path.join(self.desktop, "notes.txt"),
            "to": os.path.join(self.desktop, "Text files", "notes.txt"),
        }])

    def test_run_with_nothing_to_move_keeps_the_log(self):
        self.write("notes.txt")
        fileOrganizer.isit_mom()
        fileOrganizer.isit_mom()
        self.assertEqual(len(json.loads(self.read("organizer_log.json"))), 1)


if __name__ == "__main__":
    unittest.main()
