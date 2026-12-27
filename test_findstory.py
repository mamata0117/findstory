import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import menu
from findstory import (StoryError, bits_to_text, find_story, find_text,
                       hide_story, hide_text, text_to_bits)

STORIES = ["Hello!", "नमस्ते, यो मेरो कथा हो।", "😀🏔️", "Line 1\nLine 2"]


class TestBits(unittest.TestCase):
    def test_known_letters(self):
        self.assertEqual(text_to_bits("Hi"), "0100100001101001")
        self.assertEqual(bits_to_text("0100100001101001"), "Hi")

    def test_there_and_back(self):
        for text in STORIES + [""]:
            self.assertEqual(bits_to_text(text_to_bits(text)), text)


class PictureTest(unittest.TestCase):
    """Gives each test a new empty folder with one picture in it."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.picture = self.folder / "picture.png"
        self.secret = self.folder / "secret.png"
        Image.effect_noise((100, 80), 90).convert("RGB").save(self.picture)


class TestPicture(PictureTest):
    def test_there_and_back(self):
        for number, text in enumerate(STORIES):
            saved = hide_text(self.picture, text, self.folder / f"{number}.png")
            self.assertEqual(find_text(saved), text)

    def test_colours_change_by_one_at_most(self):
        hide_text(self.picture, "x" * 2900, self.secret)
        before = Image.open(self.picture).tobytes()
        after = Image.open(self.secret).tobytes()
        self.assertEqual(max(abs(a - b) for a, b in zip(before, after)), 1)

    def test_exact_fit_and_one_too_many(self):
        most = (100 * 80 * 3 - 72 - 32) // 8
        hide_text(self.picture, "x" * most, self.secret)
        self.assertEqual(find_text(self.secret), "x" * most)
        with self.assertRaisesRegex(StoryError, "too long"):
            hide_text(self.picture, "x" * (most + 1), self.folder / "b.png")
        self.assertFalse((self.folder / "b.png").exists())

    def test_jpg_is_saved_as_png(self):
        jpg = self.folder / "photo.jpg"
        Image.open(self.picture).save(jpg)
        saved = hide_text(jpg, "hello", self.folder / "new.jpg")
        self.assertEqual(saved.name, "new.png")
        with Image.open(saved) as image:
            self.assertEqual(image.format, "PNG")
        self.assertEqual(find_text(saved), "hello")

    def test_transparency_is_kept(self):
        see_through = Image.new("RGBA", (50, 50), (200, 100, 50, 77))
        see_through.save(self.picture)
        hide_text(self.picture, "hello", self.secret)
        self.assertEqual(Image.open(self.secret).getpixel((49, 49)),
                         (200, 100, 50, 77))
        self.assertEqual(find_text(self.secret), "hello")

    def test_original_is_never_overwritten(self):
        before = self.picture.read_bytes()
        with self.assertRaisesRegex(StoryError, "already exists"):
            hide_text(self.picture, "hello", self.picture)
        self.assertEqual(self.picture.read_bytes(), before)

    def test_clear_messages(self):
        with self.assertRaisesRegex(StoryError, "no hidden story"):
            find_text(self.picture)
        with self.assertRaisesRegex(StoryError, "File not found"):
            find_text(self.folder / "missing.png")
        notes = self.folder / "notes.txt"
        notes.write_text("not a picture")
        with self.assertRaisesRegex(StoryError, "not a picture"):
            find_text(notes)


class TestPassword(PictureTest):
    def test_there_and_back(self):
        for number, story in enumerate(STORIES):
            saved = hide_story(self.picture, story, "पासवर्ड1",
                               self.folder / f"{number}.png")
            self.assertEqual(find_story(saved, "पासवर्ड1"), story)

    def test_wrong_password(self):
        hide_story(self.picture, "hello", "right", self.secret)
        with self.assertRaisesRegex(StoryError, "Wrong password"):
            find_story(self.secret, "wrong")

    def test_story_too_long(self):
        with self.assertRaisesRegex(StoryError, "too long"):
            hide_story(self.picture, "कथा" * 1000, "pw", self.secret)

    def test_empty_story_or_password(self):
        with self.assertRaisesRegex(StoryError, "write a story"):
            hide_story(self.picture, "  ", "pw", self.secret)
        with self.assertRaisesRegex(StoryError, "type a password"):
            hide_story(self.picture, "hello", "", self.secret)


class TestMenu(PictureTest):
    def run_menu(self, answers, passwords):
        with (patch("builtins.input", side_effect=answers),
              patch("menu.getpass", side_effect=passwords),
              patch("builtins.print") as fake_print):
            menu.main()
        return "\n".join(" ".join(map(str, call.args))
                         for call in fake_print.call_args_list)

    def test_hide_find_quit(self):
        shown = self.run_menu(
            ["1", str(self.picture), "नमस्ते 😀", str(self.secret),
             "2", f'"{self.secret}"', "2", str(self.secret), "9", "3"],
            ["pw", "pw", "pw", "wrong"])
        self.assertIn("The story is:\nनमस्ते 😀", shown)
        self.assertIn("Sorry: Wrong password", shown)
        self.assertIn("Please type 1, 2 or 3.", shown)


if __name__ == "__main__":
    unittest.main()
