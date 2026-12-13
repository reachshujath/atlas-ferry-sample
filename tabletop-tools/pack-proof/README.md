# Pack Proof

**How often will a playtester see the same card twice in one pack?** Compare two ways of dealing your prototype, identify which class produces repeats and see the full distribution of extra copies. The calculation uses exact fractions, so a rare outcome never disappears because a simulation missed it.

[Download the Python script](pack_proof.py) using **Download raw file** on GitHub. Save the [example recipe](deck.csv) the same way if you want to edit it. The built-in demo needs only the script. Run locally with Python 3.9 or newer. No packages, account or network access required. On Windows, use `py -3` in place of `python` if needed.

```sh
python pack_proof.py --demo
python pack_proof.py deck.csv
python pack_proof.py deck.csv --json
```

## A three-card playtest

Draw two Paths and one Camp. The Paths pool contains four entries. Two show River and the other two show Ridge and Grove.

```csv
class,draws,face,entries
Paths,2,River,2
Paths,2,Ridge,1
Paths,2,Grove,1
Camp,1,Fire,1
Camp,1,Tent,1
```

| Method | Chance of any repeat | Average different faces |
| --- | ---: | ---: |
| Without replacement | 1/6 (16.67%) | 2.833 |
| With replacement | 3/8 (37.50%) | 2.625 |

**Without replacement**, put aside each entry after drawing it. One of the six possible pairs contains both Rivers. **With replacement**, return the entry before the next draw. Six of the sixteen ordered pairs show matching faces. A single Camp draw cannot duplicate another Camp card.

Try changing River’s entries from 2 to 1. The repeat chance becomes zero without replacement and one third with replacement. If a class has fewer entries than draws, the first method is unavailable and the second still runs.

## Prepare a recipe

Use a UTF-8 comma-separated file with the exact header above. Each row describes one face. Quote names containing commas.

- **class** identifies an independent pool. Use up to five.
- **draws** gives the number of cards taken from the whole class. Repeat that number on every row in the class. The sum across classes must be 1–18.
- **face** names a design you would count as the same card when repeated. Use one unique name per row across the entire recipe, up to 500 faces. If the same design belongs to two pools, this model cannot represent that overlap.
- **entries** counts equally likely entries showing that face, from 1 to 1,000. Use one for each distinct design if every design has equal weight. A vendor’s print quantity may have a different meaning.

Use positive whole numbers with at most four digits. Names are case-sensitive, up to 80 printable characters with no surrounding spaces. Invalid input exits with status 2. The script reads the recipe and writes results to the terminal.

## Interpret the results

Extra copies equal cards drawn minus distinct faces. Three Rivers and two Fires have three extra copies across two repeated faces. The expected distinct count averages many packs. Each class percentage describes a repeat within that class. Avoid adding percentages because several classes can repeat together.

JSON stores exact probabilities and expectations as fraction strings. The keys in `extra_copies` are counts and only possible outcomes are listed. If a method cannot run, its object contains `unavailable`.

## Assumptions and method

Each entry has the same chance at each draw from the remaining pool. Classes are independent and have fixed draw counts. The script counts subsets without replacement and ordered sequences with replacement. It combines the resulting distributions across classes. It models one pack at a time, excluding guaranteed inserts, rerolls, shared pools, print runs and correlations between packs.

[The Game Crafter’s randomizer guide](https://help.thegamecrafter.com/article/46-card-deck-randomizer) describes card classes and duplicate entries. This independent, AI-assisted design aid makes no predictions about a particular printer’s algorithm or a commercial product.
