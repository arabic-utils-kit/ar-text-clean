# ar-text-clean

A small, offline command line tool for cleaning up Arabic text and
checking its length. No dependencies beyond Python 3.8+.

## What it does

- Strips kashida/tatweel elongation marks (on by default).
- Optionally strips tashkeel (diacritics).
- Optionally folds hamzated alef variants (أ إ آ ٱ) into bare alef (ا),
  which is useful for search and deduplication.
- Tidies whitespace: collapses space runs, removes spaces before
  punctuation, trims lines, collapses repeated blank lines.
- Reports statistics: characters (with and without spaces), words,
  Arabic/Latin character counts, digits, and line count.

## Usage

```sh
# Clean a file and print the result
python3 ar_text_clean.py notes.txt

# Read from stdin
cat notes.txt | python3 ar_text_clean.py

# Full cleanup for search indexing (strips tashkeel, normalizes alef)
python3 ar_text_clean.py notes.txt --strip-diacritics --normalize-alef

# Length statistics only
python3 ar_text_clean.py notes.txt --stats

# Keep original whitespace
python3 ar_text_clean.py notes.txt --keep-whitespace
```

## Notes

- Alef normalization is meant for matching, not for text a person will
  read. The hamza carries meaning; keep the original for display.
- The tool only reads the input file. It never writes or modifies it.

## Development

Run the tests:

```sh
python3 -m unittest test_ar_text_clean -v
```

## Status

Initial release.

## License

MIT. See LICENSE.
