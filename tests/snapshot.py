"""
Behaviour snapshot used to prove that changes don't alter what Delete Save Versions does.

For every combination of Blender's "Save Versions" setting (0-5), the add-on's
"Skip Versions" preference (0-6) and three sets of existing version files
(all of .blend1-.blend5, only .blend1/.blend3/.blend5, none), it saves a
throwaway .blend in a fresh temporary folder, adds those files plus unrelated
ones (another .blend's versions, look-alike names, a folder called
"work.blend2" when that file is absent), runs the operator and records its
result, the report it printed and the files left. It also records the unsaved
case: the operator's poll, and a direct call with an empty path from a working
directory that contains ".blend1"-".blend3". Writes JSON (sorted keys).

    blender --background --factory-startup --python tests/snapshot.py -- <addon_parent_dir> <out.json>

Run it on the old code and on the new code and compare the two files.
"""

import itertools
import json
import os
import shutil
import sys
import tempfile

import addon_utils
import bpy

ARGS = sys.argv[sys.argv.index("--") + 1:]
sys.path.insert(0, os.path.abspath(ARGS[0]))
OUT = ARGS[1]
MODULE = "delete_save_versions"

FILE_SETS = {
    "all": (1, 2, 3, 4, 5),
    "gaps": (1, 3, 5),
    "none": (),
}
UNRELATED = ("other.blend", "other.blend1", "other.blend2", "work.blend1.bak",
             "work.blend11", "work_old.blend1", "notes.txt")


def capture_output(fn):
    sys.stdout.flush()
    sys.stderr.flush()
    tmp = tempfile.TemporaryFile()
    saved = (os.dup(1), os.dup(2))
    os.dup2(tmp.fileno(), 1)
    os.dup2(tmp.fileno(), 2)
    try:
        result = fn()
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os.dup2(saved[0], 1)
        os.dup2(saved[1], 2)
        os.close(saved[0])
        os.close(saved[1])
    tmp.seek(0)
    text = tmp.read().decode(errors="replace").replace("\r", "")
    tmp.close()
    return result, text


def reports(text):
    return [line for line in text.splitlines() if line.startswith(("Info:", "Warning:", "Error:"))]


def listing(folder):
    out = []
    for name in sorted(os.listdir(folder)):
        out.append(name + ("/" if os.path.isdir(os.path.join(folder, name)) else ""))
    return out


def saved_case(save_versions, skip, versions):
    folder = tempfile.mkdtemp(prefix="dsv_snap_")
    try:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "work.blend"))
        for i in versions:
            open(os.path.join(folder, "work.blend%d" % i), "w").close()
        for name in UNRELATED:
            open(os.path.join(folder, name), "w").close()
        if 2 not in versions:
            os.mkdir(os.path.join(folder, "work.blend2"))
        bpy.context.preferences.filepaths.save_version = save_versions
        bpy.context.preferences.addons[MODULE].preferences.delete_versions_from = skip
        poll = bpy.ops.dsv.delete_save_versions.poll()
        result, text = capture_output(lambda: sorted(bpy.ops.dsv.delete_save_versions()))
        return {"poll": poll, "result": result, "reports": reports(text), "files": listing(folder)}
    finally:
        bpy.ops.wm.read_homefile(use_empty=True)
        shutil.rmtree(folder, ignore_errors=True)


def unsaved_case():
    bpy.ops.wm.read_homefile(use_empty=True)
    folder = tempfile.mkdtemp(prefix="dsv_snap_")
    old_cwd = os.getcwd()
    try:
        for i in (1, 2, 3):
            open(os.path.join(folder, ".blend%d" % i), "w").close()
        os.chdir(folder)
        poll = bpy.ops.dsv.delete_save_versions.poll()
        sys.modules[MODULE].delete_save_versions("", 3, 0)
        return {"poll": poll, "files": listing(folder)}
    finally:
        os.chdir(old_cwd)
        shutil.rmtree(folder, ignore_errors=True)


def main():
    addon_utils.enable(MODULE, default_set=True)
    out = {"unsaved": unsaved_case()}
    for save_versions, skip, (set_name, versions) in itertools.product(
            range(6), range(7), FILE_SETS.items()):
        key = "save%d|skip%d|%s" % (save_versions, skip, set_name)
        out[key] = saved_case(save_versions, skip, versions)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print("Wrote %d cases to %s" % (len(out), OUT))


main()
