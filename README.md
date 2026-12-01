# Delete Save Versions for Blender

[![Blender](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmttfntn%2Fdelete-save-versions-blender%2Fmain%2Fdelete_save_versions%2Fblender_manifest.toml&query=%24.blender_version_min&label=Blender&color=E87D0D&logo=blender&logoColor=white)](https://www.blender.org/download/)
[![Release](https://img.shields.io/github/v/release/mttfntn/delete-save-versions-blender)](https://github.com/mttfntn/delete-save-versions-blender/releases/latest)
[![Download size](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmttfntn%2Fdelete-save-versions-blender%2Fmain%2F.github%2Fbadges%2Fsize.json)](https://github.com/mttfntn/delete-save-versions-blender/releases/latest)
[![Tests](https://github.com/mttfntn/delete-save-versions-blender/actions/workflows/tests.yml/badge.svg)](https://github.com/mttfntn/delete-save-versions-blender/actions/workflows/tests.yml)
[![License](https://img.shields.io/github/license/mttfntn/delete-save-versions-blender)](LICENSE)
[![Language](https://img.shields.io/github/languages/top/mttfntn/delete-save-versions-blender)](https://github.com/mttfntn/delete-save-versions-blender)

A **Delete Save Versions** button in Blender's top bar that deletes the backup copies Blender keeps next to your file every time you save: `scene.blend1`, `scene.blend2`, … If you like, it keeps the newest few.

Blender makes these copies because of **Preferences › Save & Load › Save Versions**. They are useful as a safety net, but they pile up next to every project and take as much space as the file itself.

**Requires Blender 5.3.** No other version is supported.

## Installation
1. Download `delete_save_versions-<version>.zip` from the [latest release](https://github.com/mttfntn/delete-save-versions-blender/releases/latest).
2. In Blender, open **Edit › Preferences › Get Extensions**.
3. Open the **▾** menu at the top right, choose **Install from Disk…** and pick the zip.
4. The add-on is enabled automatically. If not, enable it under **Add-ons** (search "Delete Save Versions").

To update, install the new zip the same way. It replaces the old version.

## How to use
Save your file, then click **Delete Save Versions** (trash icon) in the top bar. The status bar says *Deleted Save Versions*. The button is greyed out while the file has never been saved.

Only the versions of the **open file** are deleted: for `scene.blend`, that's `scene.blend1` up to `scene.blend<N>`, where N is your **Save Versions** setting. Other `.blend` files in the folder and their versions are left alone.

| Setting | Default | What it does |
|---|---|---|
| Skip Versions | 0 | How many of the newest versions to keep. With 2, `scene.blend1` and `scene.blend2` stay and the older ones are deleted. The status bar then says *Deleted Save Versions Except First 2* |

The setting is in **Edit › Preferences › Add-ons › Delete Save Versions**, and it applies to every file.

## Good to know
- **Deleted files don't go to the Recycle Bin or Trash.** They are gone. Ctrl+Z can't bring them back.
- **Versions above your Save Versions setting stay.** If you once had Save Versions at 5 and lowered it to 2, `scene.blend3` to `scene.blend5` are not deleted. Raise the setting temporarily to remove them.
- **A file that can't be deleted** (read-only, or open in another program) is skipped. The others are still deleted, and the status bar shows a warning with the names of the skipped files.
- The add-on asks Blender for **file access** permission, because deleting files is all it does.

## Contributing
Bug reports, ideas and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Security problems go through [SECURITY.md](SECURITY.md).

## For developers
- [HANDOVER.md](HANDOVER.md): how the project works and how to change, test and release it.
- [AGENTS.md](AGENTS.md): the same, compact, for AI coding assistants.

## License
[GPL-3.0-or-later](LICENSE). © Matteo Fontana.
