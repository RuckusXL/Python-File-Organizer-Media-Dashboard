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

    def test_undo_puts_files_back(self):
        self.write("notes.txt", text="hello")
        self.write("song.mp3")
        fileOrganizer.isit_mom()
        fileOrganizer.undo()
        self.assertEqual(self.read("notes.txt"), "hello")
        self.assertTrue(self.exists("song.mp3"))
        self.assertFalse(self.exists("organizer_log.json"))

    def test_undo_does_not_overwrite_newer_files(self):
        self.write("notes.txt", text="old")
        fileOrganizer.isit_mom()
        self.write("notes.txt", text="new")
        fileOrganizer.undo()
        self.assertEqual(self.read("notes.txt"), "new")
        self.assertEqual(self.read("notes (1).txt"), "old")

    def test_undo_skips_missing_files(self):
        self.write("a.txt")
        self.write("b.txt")
        fileOrganizer.isit_mom()
        os.remove(os.path.join(self.desktop, "Text files", "a.txt"))
        fileOrganizer.undo()
        self.assertTrue(self.exists("b.txt"))
        self.assertFalse(self.exists("a.txt"))

    def test_undo_dry_run_changes_nothing(self):
        self.write("notes.txt")
        fileOrganizer.isit_mom()
        fileOrganizer.undo(dry_run=True)
        self.assertTrue(self.exists("Text files", "notes.txt"))
        self.assertTrue(self.exists("organizer_log.json"))

    def test_undo_with_no_log_does_nothing(self):
        fileOrganizer.undo()
        self.assertEqual(os.listdir(self.desktop), [])

    def test_new_file_types_go_to_the_right_folder(self):
        expected = {
            "resume.docx": "Documents",
            "budget.xlsx": "Documents",
            "backup.zip": "Archives",
            "photo.jpeg": "Images",
            "clip.mov": "Media",
        }
        for name in expected:
            self.write(name)
        fileOrganizer.isit_mom()
        for name, folder in expected.items():
            self.assertTrue(self.exists(folder, name), name)

    def test_a_file_that_cannot_be_moved_is_skipped(self):
        self.write("locked.txt")
        self.write("song.mp3")
        real_rename = os.rename

        def rename(source, destination):
            if source.endswith("locked.txt"):
                raise PermissionError(13, "Permission denied")
            real_rename(source, destination)

        with mock.patch("os.rename", side_effect=rename):
            fileOrganizer.isit_mom()

        self.assertTrue(self.exists("locked.txt"))
        self.assertFalse(self.exists("Text files", "locked.txt"))
        self.assertTrue(self.exists("Media", "song.mp3"))
        self.assertEqual(len(json.loads(self.read("organizer_log.json"))), 1)

    @unittest.skipUnless(os.name == "nt", "only Windows locks open files")
    def test_a_file_that_is_open_on_windows_is_not_copied(self):
        self.write("open.txt")
        with open(os.path.join(self.desktop, "open.txt")):
            fileOrganizer.isit_mom()
        self.assertTrue(self.exists("open.txt"))
        self.assertFalse(self.exists("Text files", "open.txt"))

    def test_undo_can_be_retried_for_a_file_that_was_in_use(self):
        self.write("notes.txt")
        fileOrganizer.isit_mom()

        with mock.patch("os.rename", side_effect=PermissionError(13, "Permission denied")):
            fileOrganizer.undo()
        self.assertEqual(len(json.loads(self.read("organizer_log.json"))), 1)

        fileOrganizer.undo()
        self.assertTrue(self.exists("notes.txt"))
        self.assertFalse(self.exists("organizer_log.json"))


if __name__ == "__main__":
    unittest.main()
