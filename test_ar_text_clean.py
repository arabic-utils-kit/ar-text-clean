import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

import ar_text_clean as m


class TestStripTatweel(unittest.TestCase):
    def test_removes_kashida(self):
        self.assertEqual(m.strip_tatweel("العـــربية"), "العربية")

    def test_plain_text_unchanged(self):
        self.assertEqual(m.strip_tatweel("مرحبا"), "مرحبا")


class TestStripDiacritics(unittest.TestCase):
    def test_removes_tashkeel(self):
        self.assertEqual(m.strip_diacritics("بِسْمِ اللَّهِ"), "بسم الله")

    def test_keeps_letters(self):
        self.assertEqual(m.strip_diacritics("سلام"), "سلام")


class TestNormalizeAlef(unittest.TestCase):
    def test_folds_variants(self):
        self.assertEqual(m.normalize_alef("أحمد إبراهيم آمن"), "احمد ابراهيم امن")

    def test_bare_alef_unchanged(self):
        self.assertEqual(m.normalize_alef("اسم"), "اسم")


class TestTidyWhitespace(unittest.TestCase):
    def test_collapses_space_runs(self):
        self.assertEqual(m.tidy_whitespace("مرحبا   بالعالم"), "مرحبا بالعالم")

    def test_removes_space_before_punctuation(self):
        self.assertEqual(m.tidy_whitespace("كيف حالك ؟ بخير"), "كيف حالك؟ بخير")

    def test_collapses_blank_lines(self):
        self.assertEqual(m.tidy_whitespace("أ\n\n\n\nب"), "أ\n\nب")

    def test_trims_line_edges(self):
        self.assertEqual(m.tidy_whitespace("  مرحبا  "), "مرحبا")


class TestCleanPipeline(unittest.TestCase):
    def test_defaults_only_strip_tatweel_and_ws(self):
        messy = "أهــلا   بك  ؟"
        self.assertEqual(m.clean(messy), "أهلا بك؟")

    def test_full_pipeline(self):
        text = "بِسْمِ اللَّهِ   الرَّحْمَٰنِ"
        self.assertEqual(
            m.clean(text, do_diacritics=True, do_alef=True),
            "بسم الله الرحمن",
        )


class TestStats(unittest.TestCase):
    def test_counts(self):
        s = m.stats("مرحبا hello 123")
        self.assertEqual(s["words"], 3)
        self.assertEqual(s["arabic_chars"], 5)
        self.assertEqual(s["latin_chars"], 5)
        self.assertEqual(s["digits"], 3)

    def test_empty_text(self):
        s = m.stats("")
        self.assertEqual(s["chars"], 0)
        self.assertEqual(s["lines"], 0)


class TestCli(unittest.TestCase):
    def test_stats_flag_on_file(self):
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", delete=False, suffix=".txt"
        ) as fh:
            fh.write("مرحبا بالعالم")
            path = fh.name
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = m.main([path, "--stats"])
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn("words: 2", out)
            self.assertIn("arabic characters: 12", out)
        finally:
            os.unlink(path)

    def test_clean_to_stdout(self):
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", delete=False, suffix=".txt"
        ) as fh:
            fh.write("أهــلا   بالعالم")
            path = fh.name
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                m.main([path])
            self.assertEqual(buf.getvalue(), "أهلا بالعالم\n")
        finally:
            os.unlink(path)


class TestStatsLines(unittest.TestCase):
    def test_trailing_newline_not_counted_as_extra_line(self):
        self.assertEqual(m.stats("hello\n")["lines"], 1)

    def test_counts_all_lines(self):
        self.assertEqual(m.stats("a\nb\nc")["lines"], 3)

    def test_empty_text_has_no_lines(self):
        self.assertEqual(m.stats("")["lines"], 0)

if __name__ == "__main__":
    unittest.main()
