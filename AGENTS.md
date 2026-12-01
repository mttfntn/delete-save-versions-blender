# AGENTS.md: Delete Save Versions (Blender add-on)

Top-bar button that deletes the open .blend's save versions (`<stem>.blend1` … `<stem>.blend<N>`, N = `preferences.filepaths.save_version`), keeping the newest `delete_versions_from` ("Skip Versions" preference). Blender **5.3 only**. Extension format, one module, no dependencies. Python. GPL-3.0-or-later. Not a fork (port of the author's MFTK "Delete Save Versions" tool). Public repo `github.com/mttfntn/delete-save-versions-blender`, branch `main`. Human docs: `HANDOVER.md`.

## Commands
```
blender --background --factory-startup --python tests/test_blender.py [-- <addon_parent_dir>]   # 22 tests, exit 1 on failure
blender --background --factory-startup --python tests/snapshot.py -- <addon_parent_dir> out.json # 127-case behaviour dump
python build.py                                                                                  # -> dist/delete_save_versions-<ver>.zip
blender --factory-startup --command extension validate dist/delete_save_versions-<ver>.zip
```
`<addon_parent_dir>` = folder containing the `delete_save_versions` package (default: repo root). Windows Blender: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.

**Isolation** (required): never test in the user's running Blender (it may be reachable through an MCP socket; don't use that for tests) or their real profile, and **never run the operator next to a real project: it deletes files permanently**. Set `BLENDER_USER_CONFIG`, `BLENDER_USER_SCRIPTS`, `BLENDER_USER_EXTENSIONS` to scratch dirs **that already exist** (a missing dir is silently ignored for some files, which then land in the real profile), and use `--factory-startup`. File tests: temp folder, throwaway .blend (`wm.save_as_mainfile`), remove the folder afterwards.

## Architecture (`delete_save_versions/__init__.py`)
- `delete_save_versions(blend_path, save_versions=1, skip_versions=0)` → `(deleted, failed)`: for `i` in `skip_versions+1 .. save_versions`, path `dirname/stem.blend<i>`; delete only if `os.path.isfile`; `OSError` on remove → `failed`, continue. Empty path → `([], [])`.
- `DSV_AddonPreferences` (`bl_idname = __package__`): `delete_versions_from` IntProperty, name "Delete Versions From", default 0, min 0; `draw` shows it as "Skip Versions".
- `DSV_OT_delete_save_versions`, `bl_idname = "dsv.delete_save_versions"`, label "Delete Save Versions", `bl_description` = tooltip, `{'REGISTER'}` (no UNDO: disk). `poll` = `bpy.data.is_saved`. `execute`: reads `context.preferences.addons[__package__].preferences`, calls the function with `bpy.data.filepath`; report INFO `Deleted Save Versions[ Except First N]`, or WARNING `<same>, but could not delete a.blend1, …`; always `FINISHED`.
- `draw_top_bar` appended to `TOPBAR_HT_upper_bar`; draws only when `context.region.alignment == 'TOP'` (that header is drawn in the TOP and RIGHT regions).
- `classes`, `register`, `unregister`.

## Rules and pitfalls
- No docstrings on Operator classes (tooltips): use `bl_description` and `#` comments.
- Keep `delete_save_versions`, `draw_top_bar`, `DSV_AddonPreferences`, `DSV_OT_delete_save_versions`, `delete_versions_from` names: tests use them.
- `Operator.report` can't be monkeypatched (C method). Tests capture fds 1/2: headless Blender prints `Info: <msg>` / `Warning: <msg>`.
- Operator label/tooltip: `bpy.ops.dsv.delete_save_versions.get_rna_type()`; `bpy.types.X.bl_rna.name` is the class name.
- POSIX deletes read-only files; to force `OSError` there, make the folder read-only (the test does).
- Manifest `tagline` max 64 chars (the current one is exactly 64). Version lives only in `blender_manifest.toml`. No `bl_info`.
- No fallbacks for older Blender (5.3 only).

## How changes were verified (handover pass, Dec 2026)
- Baseline = commit `ece9619` (add-on as installed in the user's 5.3 profile, byte-identical). Tests written against it: 21/21. Final: 22/22 on Blender 5.3.0 (scratch profile, stayed empty) and in CI.
- Bug reproduced first, then fixed: read-only `work.blend1` → `PermissionError`, operator RuntimeError, `work.blend2`/`work.blend3` left. Regression test fails on the old code.
- `tests/snapshot.py`, 127 cases: baseline vs final byte-identical (the fix only changes the error path, which the snapshot doesn't hit). Two runs of the same code byte-identical.
- Unused-code pass with an AST script: removed the `delete_all` branch (callers only passed `False`; owner's decision). Kept Blender callbacks (`register`, `unregister`, `poll`, `execute`, `draw`) though unreferenced in code.
- Unsaved-file guard checked: `poll` False, and a direct call with `""` from a working directory containing `.blend1`–`.blend3` deletes nothing.

## Release checklist
1. Bump `version` in `delete_save_versions/blender_manifest.toml` (README badges read it and the release; the release job writes `.github/badges/size.json`).
2. Run the tests locally. Commit and push to `main`. Confirm Tests is green (`gh run list`).
3. `git tag -a vX.Y.Z -m "<notes>"`, then `git push origin vX.Y.Z`.
4. Watch Release (`gh run watch`). Check `gh release view vX.Y.Z` has the zip, and the download-size badge updated. `git pull` (the release adds the badge commit).

## Git and CI
- Single branch `main`, remote `origin`; no other branches. The release job commits `.github/badges/size.json` to `main` as `github-actions[bot]` (`.github/scripts/update-size-badge.sh`, rebase + retry), so `git pull` after a release. Don't hand-edit or delete that file. Small commits, messages say how the change was verified. `.gitattributes` forces LF.
- `tests.yml`: push to main, PRs, manual, and `workflow_call`. Blender 5.3.0 via `.github/scripts/get-blender.sh` (official server + 3 mirrors, curl retries, SHA-256 check); only the tarball is cached. Scratch profile dirs created first. Tests, then build + `extension validate`. **No workflow artifacts**.
- `release.yml`: on tag `v*.*.*` → reuses tests → fetches the tag object explicitly (checkout only gets the commit) → tag must equal the manifest version and be annotated → notes from the tag message → `gh release create --verify-tag` with the zip, title "Delete Save Versions vX.Y.Z" → size to `.github/badges/size.json` on `main` (job-token pushes don't trigger Tests).
- `dist/` and `*.zip` are gitignored.
