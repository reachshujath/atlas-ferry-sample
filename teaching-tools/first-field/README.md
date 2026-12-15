# First Field

**Could an incoming flashcard change an answer in a different deck?** Compare two prepared tables before a text import. See which rows need review when you match by note type alone versus note type and deck. Find blank replacements, repeated prompts and spelling differences without printing the notes.

[Get first_field.py](first_field.py) · [More teaching tools](../README.md)

Open the script link and select **Download raw file**. Run it in the saved folder with Python 3.9 or later. No extra packages. The script reads only the tables you supply. It does not open Anki, change files or send data anywhere.

## Try it with six incoming notes

```sh
python first_field.py --demo
```

Use `py -3` on Windows or `python3` on macOS or Linux as needed.

| Incoming record | What to investigate |
| --- | --- |
| 1 | The English prompt “cat” already has a French answer. An incoming Spanish answer matches by type alone. Adding the deck removes that match. Confirm which deck should change. |
| 2 | The answer to “red” is blank in the incoming table. Check the source before updating. |
| 3 | “Sun” and “sun” differ. Inspect this spelling warning before adding a new note. |
| 4 | The answer to “tree” is unchanged. |
| 5 and 6 | Two incoming rows for “book” give different answers. Resolve the ambiguity first. |

## Prepare two comparison copies

Back up your collection first. Use one row per plain-text note with exactly these four headers in this order. The tables below are **working copies for this checker**. Do not import them directly into Anki.

**current.csv** should cover all relevant decks. For a type-only comparison include the same note type from other decks too.

```csv
type,deck,front,back
Basic,French,cat,chat
Basic,French,red,rouge
Basic,French,sun,soleil
Basic,French,tree,arbre
```

**incoming.csv** should contain the intended destination deck and note type for each incoming row.

```csv
type,deck,front,back
Basic,Spanish,cat,gato
Basic,French,red,
Basic,French,Sun,soleil
Basic,French,tree,arbre
Basic,French,book,livre
Basic,French,book,ouvrage
```

Use the actual first note field for `front`, even if it is an ID. Use the answer field you want to check for `back`. Preserve spaces, accents and leading zeros. Use full deck names. Quote fields containing commas or line breaks and double any embedded quotes. Save both files as UTF-8, using the same separator.

```sh
python first_field.py current.csv incoming.csv
python first_field.py current.csv incoming.csv --json
python first_field.py current.tsv incoming.tsv --tsv
```

## Interpret the two reports

Data records start at **1 after the header**. A quoted multiline field belongs to one record. A dash means no current row matched. Start with the scope-sensitive list. It marks incoming records whose group, matching rows or spelling warnings change when deck is included.

* **changed_back** and **blank_replacement** identify a possible change on a one-to-one match. **same_back** means the two answers are identical.
* **ambiguous** means several current or incoming rows share the key. The checker never selects a winner. **no_exact_match** means no exact key was found in the supplied snapshot.
* **cross_deck** means an exact match group spans decks. **blank_incoming** flags a group containing an empty or whitespace-only answer. **similar_spelling** flags another front that agrees after trimming, case folding and Unicode NFC normalization. These near matches are never silently combined.
* Counts refer to incoming records. Flags apply to whole groups and may overlap. Reports omit note contents but can reveal row relationships. Keep them private.

**Limits.** This is a literal comparison of prepared data. Anki's actual behavior depends on settings, mapping and version. Check its [text import manual](https://docs.ankiweb.net/importing/text-files.html) and preview before importing. Exclude GUID-based matching, notes spanning several decks, HTML, media, cloze syntax, tags and extra fields. Some markup is rejected, but the script cannot detect every unsupported case. Neither scope predicts whether an update will occur.

Each table accepts 1–25,000 records, up to 4 MiB and 8,192 characters per field. Use nonblank types, decks and fronts. Do not pad types or decks with spaces. Exit 0 means the comparison ran, even if it found issues. Exit 2 means an input error.

Version 1.0 · Free, independent, AI-assisted code and documentation. Tested on synthetic tables. No affiliation with Anki.
