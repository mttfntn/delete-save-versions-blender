# Handover: Delete Save Versions

## What it is
A Blender add-on (extension format) that puts a **Delete Save Versions** button in the top bar. It deletes the open file's save versions (`<name>.blend1` … `<name>.blend<N>`, N = Blender's *Save Versions* preference), optionally keeping the newest few. User-facing description: [README.md](README.md).

- Language: Python, one module, no dependencies.
- Supported: **Blender 5.3 only** (manifest `blender_version_min = 5.3.0`, `blender_version_max = 5.4.0`).
- Platforms: pure `bpy` and `os`, nothing platform-specific. Made and checked on Windows 11; CI runs the tests on Linux.
- License: GPL-3.0-or-later. Not a fork. It is a port of the "Delete Save Versions" tool inside the author's own MFTK add-on (made with Scripting Nodes), with fixes (see "How changes were verified" in AGENTS.md).
- Repository: `github.com/mttfntn/delete-save-versions-blender` (public), branch `main`.

## What you need
- Blender 5.3. On this machine: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
- Python 3 (any recent version) for `build.py`.
- `git` and the GitHub CLI `gh`, logged in, for releases.

## Files

| Path | What it is |
|---|---|
| `delete_save_versions/__init__.py` | The whole add-on: the delete function, preferences, operator, top-bar button, registration |
| `delete_save_versions/blender_manifest.toml` | Extension manifest. **The only place the version number lives** |
| `tests/test_blender.py` | Blender-side tests (run headless) |
| `tests/snapshot.py` | Behaviour snapshot: runs the operator over 126 combinations of settings and existing files, plus the unsaved case, and dumps the result, report and remaining files to JSON, to compare two versions of the code |
| `build.py` | Builds `dist/delete_save_versions-<version>.zip` (manifest + module + LICENSE) |
| `.github/workflows/tests.yml` | CI: tests on Blender 5.3.0, build and validate the package |
| `.github/workflows/release.yml` | Release: on a `vX.Y.Z` tag, test, build, publish a GitHub release, update the download-size badge on `main` |
| `.github/scripts/get-blender.sh` | Downloads Blender 5.3.0 for CI with retries, mirrors and a checksum |
| `.github/scripts/update-size-badge.sh` | Release step: writes the zip's size to `.github/badges/size.json` on `main` |
| `.github/badges/size.json` | The download-size badge's data, written by the release job |
| `.github/ISSUE_TEMPLATE/`, `.github/pull_request_template.md` | Bug report and feature request forms, pull request checklist |
| `CONTRIBUTING.md`, `SECURITY.md` | How to contribute; how to report security problems privately |
| `LICENSE` | GPL-3.0 text (also shipped in the zip) |
| `README.md`, `HANDOVER.md`, `AGENTS.md` | Docs. Not shipped in the zip |

## How it works
1. **`delete_save_versions(blend_path, save_versions, skip_versions)`** does the file work and knows nothing about the UI. For numbers `skip_versions + 1` to `save_versions` it builds `<folder>/<stem>.blend<i>` (stem = file name without `.blend`) and deletes it if it is a file. Folders with such a name, other `.blend` files' versions and numbers above `save_versions` are never touched. An empty path (unsaved file) does nothing. A file that raises `OSError` on delete is skipped. Returns `(deleted, failed)` lists of paths.
2. **Preferences.** `DSV_AddonPreferences` (`bl_idname = __package__`) has one property, `delete_versions_from` ("Delete Versions From", integer, default 0, min 0), drawn as "Skip Versions".
3. **Operator** `dsv.delete_save_versions` (class `DSV_OT_delete_save_versions`, label and button "Delete Save Versions"). `poll` is `bpy.data.is_saved`. `execute` calls the function with `bpy.data.filepath`, `context.preferences.filepaths.save_version` and the preference, then reports INFO `Deleted Save Versions[ Except First N]`, or WARNING `…, but could not delete <names>` when some files failed. It always returns `FINISHED`. Not undoable (files are deleted from disk).
4. **Top bar.** `draw_top_bar` is appended to `TOPBAR_HT_upper_bar`. Blender draws that header in two regions, the main one (alignment `TOP`) and the `RIGHT` one; the button is added only when `context.region.alignment == 'TOP'`, so it shows once.

## How to make a change
1. Edit `delete_save_versions/__init__.py`.
2. Run the tests (below). Add a test for any behaviour you change or bug you fix.
3. If the change should not alter results, run the behaviour snapshot on the old and new code and compare (below).
4. To try it by hand, build the zip and install it in a **scratch profile**, never your everyday one (below). **Never click the button on a real project to test it**: it deletes files for good. Use a throwaway .blend in a temporary folder.
5. Commit small, clear steps and push to `main`. CI must be green.

## How to run the tests
Always isolated: a scratch profile and `--factory-startup`, never a running Blender or your real profile. **Create the scratch folders first**: Blender only uses a `BLENDER_USER_*` folder that exists, and otherwise falls back to your real profile for some files.

```bash
mkdir -p /tmp/dsv/config /tmp/dsv/scripts /tmp/dsv/extensions
export BLENDER_USER_CONFIG=/tmp/dsv/config BLENDER_USER_SCRIPTS=/tmp/dsv/scripts BLENDER_USER_EXTENSIONS=/tmp/dsv/extensions
blender --background --factory-startup --python tests/test_blender.py
```
This prints `PASS`/`FAIL` per test, then `N/N passed` (22 tests). The exit code is 1 on any failure. To test other code, pass the folder that contains a `delete_save_versions` package: `... --python tests/test_blender.py -- /path/to/parent`. Every test that touches files works in its own temporary folder and deletes it.

Behaviour comparison between two versions:
```bash
mkdir -p /tmp/old && git archive <old-commit> delete_save_versions | tar -x -C /tmp/old
blender --background --factory-startup --python tests/snapshot.py -- /tmp/old old.json
blender --background --factory-startup --python tests/snapshot.py -- .        new.json
```
Then compare the two files: identical means no change. The snapshot is deterministic (two runs of the same code are byte-identical).

Trying the built package by hand, in a throwaway profile:
```bash
python build.py
blender --factory-startup --command extension validate dist/delete_save_versions-<version>.zip
```
Then start Blender with the same `BLENDER_USER_*` variables and install the zip from **Preferences › Get Extensions › Install from Disk**.

## How to make a release
1. Bump `version` in `delete_save_versions/blender_manifest.toml`.
2. Nothing to change in `README.md`: the badges read GitHub, the manifest and `.github/badges/size.json`.
3. Run the tests locally. Commit and push to `main`. Wait for the Tests workflow to pass (`gh run list`).
4. Create an **annotated** tag whose message is the release notes, and push it:
   ```bash
   git tag -a vX.Y.Z -m "What changed"
   git push origin vX.Y.Z
   ```
5. The Release workflow tests again, checks that the tag matches the manifest version, builds the zip, publishes the release with the tag message as notes, and commits the zip's size to `.github/badges/size.json` on `main`. Pull afterwards (`git pull`), since that adds a commit. Check with `gh release view vX.Y.Z`.

## Bringing in updates from the original project
Not applicable: this project is not a fork. The MFTK add-on it came from is the author's own and is not tracked here; nothing flows back automatically. MFTK's own copy of the tool still has the two bugs fixed here (no `poll`, so an unsaved file looked in Blender's working directory; one undeletable file stopped the rest).

## Things to know
- **`.github/badges/size.json` is written by the release job.** The README's download-size badge reads it (shields.io can't read release-download URLs). Don't edit or delete it by hand. After a release, `main` has one extra commit from `github-actions[bot]`, so pull before your next change.
- **Operator reports in tests.** `Operator.report` is a C method; patching it in Python captures nothing. Headless Blender prints reports as `Info: <message>` to the console, so the tests capture file descriptors 1 and 2 (`capture_output`).
- **The operator's label and tooltip** are on `bpy.ops.dsv.delete_save_versions.get_rna_type()`, not on `bpy.types.DSV_OT_delete_save_versions.bl_rna` (whose `name` is the class name).
- **Don't give Operator classes docstrings.** Blender shows them as tooltips. Use `bl_description` and `#` comments.
- **Preferences need the add-on's entry.** `execute` reads `context.preferences.addons[__package__]`. Installed normally that always exists; a tool that loads the module without enabling it as an add-on gets a `KeyError`.
- **Isolation pitfall:** `BLENDER_USER_CONFIG` pointing at a folder that doesn't exist yet is ignored for recent files, recent searches and `recents.toml`, which then go to the real profile. Create the folders first.
- `bl_info` is not used: extensions read the manifest.
- MFTK has its own operator `mftk.delete_save_versions` with the same button text. The ids differ, so both can be enabled, but then the top bar shows two buttons.

## Known limits
- Versions above the current *Save Versions* number are not deleted (by design, as in MFTK).
- Deletion is permanent: no Recycle Bin, no undo.
- The top-bar button was checked visually in Blender 5.3 on Windows only. CI runs headless and can't test drawing.
- The read-only test uses a read-only file on Windows and a read-only folder on Linux; a file locked by another program on Windows takes the same `OSError` path but isn't tested.
