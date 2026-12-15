# Frame Reunion

**Which animation frames still need work after a render split across several computers?** Collect small JSON inventories before moving the images. See which machine holds a frame, which copies match byte for byte, and where you need to compare competing renders.

[Get frame_reunion.py](frame_reunion.py) · [More tools](../README.md)

Select **Download raw file** on the script page. Run it offline with Python 3.9 or later. No extra packages or Blender installation needed. Use `py -3` on Windows or `python3` on macOS and Linux if needed.

## Try a six-frame example

```sh
python frame_reunion.py demo
```

| Frame | Evidence | Next step |
| --- | --- | --- |
| 1 | A has one nonempty file | Inspect A's image. |
| 2 | A has an empty placeholder | Check whether the render stopped. |
| 3 | Neither computer reported a file | Check the naming settings and render queue. |
| 4 | A and B have matching sizes and SHA-256 hashes | Check one copy before transferring it. |
| 5 | Same size but different hashes | Compare both versions before choosing one. |
| 6 | B could not read the file | Resolve the read problem and scan again. |

Only **2–3** appear under **Review for rerender**. Ranges include both ends. The tool never starts a render, chooses between conflicting files or changes your images.

## Use two real machines

Suppose your shot runs from 1 through 240. The files are named `bridge_0001.png` through `bridge_0240.png`. Both machines have a local folder called `frames`, each with some of the output. Stop writes and use stable local copies. Put the script next to the folder.

**On machine A** run this command.

```sh
python frame_reunion.py scan frames A.json --node A --job bridge-beauty-v3 --first 1 --last 240 --prefix bridge_
```

**On machine B** use the same full range and settings, even if it handled only the even frames.

```sh
python frame_reunion.py scan frames B.json --node B --job bridge-beauty-v3 --first 1 --last 240 --prefix bridge_
```

**On the review computer**, place the two reports next to the script. List every expected machine, even when a report is late. Do not include spaces between names.

```sh
python frame_reunion.py merge --expect A,B A.json B.json
python frame_reunion.py merge --expect A,B A.json --json
```

The second command demonstrates a pending report. B is missing, so any unresolved frames stay unknown. Add its file and run the first command when it arrives. Use `--json` on a complete merge for a per-frame list. Reports include identifiers, naming settings, byte counts and hashes. Keep them private.

## Avoid false gaps

* Use one shot, pass, camera, revision and consecutive range per job. Choose unique job and machine IDs of 1–48 ASCII letters, digits, underscores or hyphens. The tool trusts those labels and cannot detect a mislabelled revision.
* Defaults are an empty prefix, `--width 4` digits and `--ext png`. For `cloud.00125.exr`, use `--prefix cloud. --width 5 --ext exr`. The prefix is literal, up to 96 ASCII letters, digits, spaces, dots, underscores or hyphens. The extension is 1–8 letters or digits. Keep case and padding consistent.
* Only the top level is scanned. Check the folder, prefix, extension and inventory counts on each machine. Different names, formats, nested outputs or intentional skips can look like gaps. An entirely unmatched scan stops. Never omit a machine just to clear a warning.
* Save each scan to a fresh JSON file outside the source folder. Use trusted reports from the same version. Checksums help detect accidental edits. They cannot prove origin. Re-scan after any changes. Mixed settings or duplicate machine names stop a merge.
* Missing and empty frames are candidates for review only after all reports arrive. A nonempty copy takes precedence over an empty placeholder. Unreadable entries, including matching symbolic links, block rerender suggestions for that frame. Known conflicts remain visible even when another report is pending. Different file metadata can change a hash. Nonempty files can still be damaged or black. Check your images visually.

**Limits.** 1–16 machines, up to 100,000 consecutive nonnegative frames, 200,000 directory entries and 256 GiB of matching files per scan. Up to 12 MiB per report and 250,000 rows per merge. Hashing reads all matched bytes and can take time. Exit 0 means the command completed, even with findings. Exit 2 indicates an input or output error.

[Multi-computer rendering problem](https://blender.stackexchange.com/questions/5010/how-to-render-specific-frames-of-an-animation/217910) · Free, independent, AI-assisted tool and guide. Version 1.0 tested with synthetic files.
