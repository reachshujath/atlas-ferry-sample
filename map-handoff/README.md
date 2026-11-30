# Map Handoff 1.0

Send a Tiled level to a collaborator with its artwork intact. Map Handoff starts from one map, follows its external tilesets, object templates and raster images, and shows exactly which files will go into a ZIP. The recipient can extract the ZIP anywhere and open the map in Tiled.

[Download map_handoff.py](https://raw.githubusercontent.com/reachshujath/atlas-ferry-sample/main/map-handoff/map_handoff.py) · [Download a practice map](https://raw.githubusercontent.com/reachshujath/atlas-ferry-sample/main/canal-works/Canal-Works-1.0.zip)

## Make your first handoff

You need Python 3.8 or newer. The recipient only needs Tiled. Everything runs on your computer.

1. Download the script and the practice map. Extract the practice ZIP into a folder named `canal` next to the script. Check that `canal/sample-quay.tmj` exists.
2. From the folder containing the script, preview the files that a collaborator would receive.

   ```sh
   python map_handoff.py sample-quay.tmj --root canal
   ```

   You should see three files: `sample-quay.tmj`, `canal-works.tsj` and `canal-works.png`. The kit's preview artwork and guide stay out of the handoff.

3. Write the handoff, then extract it in a new folder and open `sample-quay.tmj`.

   ```sh
   python map_handoff.py sample-quay.tmj --root canal --zip quay-handoff.zip
   ```

On Windows you can use `py -3` in place of `python`. On macOS or Linux you can use `python3`. For your own project, pass the common folder containing the level and its art as `--root`, and the path from that folder to the map as the first argument, for example `maps/harbor.tmj`. Quote paths containing spaces.

## When a handoff stops

| Message | What to do |
| --- | --- |
| Missing file or path spelling mismatch | Reconnect the missing asset in Tiled and check the case of every folder and filename. |
| Reference leaves project root | Choose the shared parent of the map and its art, then adjust the map argument. For an absolute path, move the asset into the project and reconnect it in Tiled. |
| Custom class or file property needs manual review | Review the custom resources and package this map manually. |
| Output already exists | Choose a new ZIP filename. On macOS or Linux, write to a disk that supports hard links, such as APFS or ext4. |

## Scope

Supports modern Tiled XML and JSON maps, external and embedded tilesets, nested groups, object templates, image layers and image-collection tiles. Supported external images are PNG, JPEG, BMP, GIF and WebP. Every included file keeps its original bytes and its path relative to the project root. The script holds the selected files in memory, so available RAM limits handoff size.

This is an editor handoff for maps you control. Game scripts, project-level class definitions, resources referenced only by custom strings and engine-specific dependencies need separate review. The check covers file references. It does not validate game logic, decode images or grant rights to redistribute third-party artwork. Share the ZIP only after reviewing the file list.

Free to use and adapt for personal and commercial projects and internal team workflows. You keep the rights to your own maps and artwork. AI-assisted development and documentation. Independent of the Tiled project.

For a different map-maintenance job, [Atlas Ferry](https://reachshujath.itch.io/atlas-ferry) transfers tile metadata when an artist rearranges a sprite sheet.
