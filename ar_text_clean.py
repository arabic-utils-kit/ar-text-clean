#!/usr/bin/env python3
"""ar-text-clean: Arabic text cleanup and statistics.

Stdlib-only command line tool. Reads from a file or stdin, applies the
cleanup steps you choose, and can report length statistics.
"""
import argparse
import re
import sys

TATWEEL = "ـ"

# Arabic harakat (tashkeel) and Quranic annotation marks.
DIACRITICS_RE = re.compile(
    "[ً-ْٰۖ-ۜ۟-۪ۤۧۨ-ۭ]"
)

ALEF_VARIANTS = {
    "أ": "ا",  # alef with hamza above
    "إ": "ا",  # alef with hamza below
    "آ": "ا",  # alef with madda
    "ٱ": "ا",  # alef wasla
}

ARABIC_RE = re.compile(r"[؀-ۿ]")
LATIN_RE = re.compile(r"[A-Za-z]")
DIGIT_RE = re.compile(r"[0-9٠-٩]")
WHITESPACE_RUN_RE = re.compile(r"[ \t]+")
SPACE_BEFORE_PUNCT_RE = re.compile(r" +([،؛,.!؟?،:])")
MANY_BLANK_LINES_RE = re.compile(r"\n{3,}")


def strip_tatweel(text):
    """Remove the kashida/tatweel elongation character."""
    return text.replace(TATWEEL, "")


def strip_diacritics(text):
    """Remove Arabic diacritics (tashkeel)."""
    return DIACRITICS_RE.sub("", text)


def normalize_alef(text):
    """Fold hamzated/madda alef variants into bare alef.

    Useful for search and deduplication. Not appropriate for text where
    the hamza carries meaning for the reader (e.g. Quranic text).
    """
    for variant, bare in ALEF_VARIANTS.items():
        text = text.replace(variant, bare)
    return text


def tidy_whitespace(text):
    """Collapse space runs, drop spaces before punctuation, trim lines,
    and collapse 3+ blank lines into one blank line."""
    text = SPACE_BEFORE_PUNCT_RE.sub(r"\1", text)
    lines = [WHITESPACE_RUN_RE.sub(" ", line).strip() for line in text.splitlines()]
    return MANY_BLANK_LINES_RE.sub("\n\n", "\n".join(lines)).strip()


def clean(text, do_tatweel=True, do_diacritics=False, do_alef=False, do_ws=True):
    """Run the cleanup pipeline in a safe order."""
    if do_tatweel:
        text = strip_tatweel(text)
    if do_diacritics:
        text = strip_diacritics(text)
    if do_alef:
        text = normalize_alef(text)
    if do_ws:
        text = tidy_whitespace(text)
    return text


def stats(text):
    """Return length statistics for the text."""
    chars = len(text)
    no_spaces = sum(1 for c in text if not c.isspace())
    words = len(text.split())
    return {
        "chars": chars,
        "chars_no_spaces": no_spaces,
        "words": words,
        "arabic_chars": len(ARABIC_RE.findall(text)),
        "latin_chars": len(LATIN_RE.findall(text)),
        "digits": len(DIGIT_RE.findall(text)),
        "lines": text.count("\n") + (1 if text else 0),
    }


def format_stats(s):
    return (
        "characters: {chars}\n"
        "characters (no spaces): {chars_no_spaces}\n"
        "words: {words}\n"
        "arabic characters: {arabic_chars}\n"
        "latin characters: {latin_chars}\n"
        "digits: {digits}\n"
        "lines: {lines}"
    ).format(**s)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Clean up Arabic text and report length statistics."
    )
    parser.add_argument("file", nargs="?", help="input file (omit to read stdin)")
    parser.add_argument("--strip-tatweel", action="store_true",
                        help="remove kashida elongation marks (on by default)")
    parser.add_argument("--keep-tatweel", dest="strip_tatweel", action="store_false",
                        help="keep kashida elongation marks")
    parser.set_defaults(strip_tatweel=True)
    parser.add_argument("--strip-diacritics", action="store_true",
                        help="remove tashkeel")
    parser.add_argument("--normalize-alef", action="store_true",
                        help="fold أ إ آ ٱ into ا (for search/dedup, not for display)")
    parser.add_argument("--keep-whitespace", action="store_true",
                        help="do not tidy spaces and blank lines")
    parser.add_argument("--stats", action="store_true",
                        help="print statistics instead of the cleaned text")
    args = parser.parse_args(argv)

    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    cleaned = clean(
        text,
        do_tatweel=args.strip_tatweel,
        do_diacritics=args.strip_diacritics,
        do_alef=args.normalize_alef,
        do_ws=not args.keep_whitespace,
    )

    if args.stats:
        print(format_stats(stats(cleaned)))
    else:
        sys.stdout.write(cleaned + ("\n" if cleaned else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
