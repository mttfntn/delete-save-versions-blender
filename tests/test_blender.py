"""
Blender-side tests for the Delete Save Versions add-on.

Run headless, from the repository root, in a scratch profile:
    blender --background --factory-startup --python tests/test_blender.py [-- <addon_parent_dir>]

<addon_parent_dir> is the folder that contains the `delete_save_versions`
package (default: the repository root). The add-on is enabled with
addon_utils. Every test that touches files works in its own temporary folder,
saves a throwaway .blend there and deletes the folder afterwards.
Prints PASS/FAIL per test and "N/N passed"; exits with code 1 on failure.
"""

import os
import shutil
import stat
import sys
import tempfile
import traceback
import types

import addon_utils
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.path.insert(0, os.path.abspath(ARGS[0] if ARGS else os.path.join(HERE, "..")))
MODULE = "delete_save_versions"
OP_IDNAME = "dsv.delete_save_versions"


def mod():
    return sys.modules[MODULE]


def prefs():
    return bpy.context.preferences.addons[MODULE].preferences


def touch(folder, name):
    path = os.path.join(folder, name)
    open(path, "w").close()
    return path


def listing(folder):
    return sorted(os.listdir(folder))


class TempFolder:
    """A temporary folder, removed on exit; `blend` is a saved .blend inside it."""

    def __init__(self, save=True, stem="work"):
        self.save = save
        self.stem = stem

    def __enter__(self):
        self.path = tempfile.mkdtemp(prefix="dsv_test_")
        self.blend = os.path.join(self.path, self.stem + ".blend")
        if self.save:
            # copy=True writes the file without making it the open file.
            bpy.ops.wm.save_as_mainfile(filepath=self.blend, copy=True)
        return self

    def __exit__(self, *exc):
        shutil.rmtree(self.path, ignore_errors=True)


class OpenSaved(TempFolder):
    """Like TempFolder, but the throwaway .blend becomes the open file (this
    headless instance only); a new empty file is loaded again on exit."""

    def __enter__(self):
        self.path = tempfile.mkdtemp(prefix="dsv_test_")
        self.blend = os.path.join(self.path, self.stem + ".blend")
        bpy.ops.wm.save_as_mainfile(filepath=self.blend)
        return self

    def __exit__(self, *exc):
        bpy.ops.wm.read_homefile(use_empty=True)
        shutil.rmtree(self.path, ignore_errors=True)


def capture_output(fn):
    """Run fn and return (result, text Blender printed). Headless Blender prints
    operator reports as "Info: <message>" to the console (C level, so fd 1/2)."""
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
    text = tmp.read().decode(errors="replace")
    tmp.close()
    return result, text


# --- registration --------------------------------------------------------------

def test_registered():
    assert hasattr(bpy.types, "DSV_OT_delete_save_versions")
    assert mod().DSV_AddonPreferences.is_registered
    assert mod().DSV_AddonPreferences.bl_idname == MODULE
    assert mod().draw_top_bar in bpy.types.TOPBAR_HT_upper_bar._dyn_ui_initialize()


def test_operator_texts():
    rna = bpy.ops.dsv.delete_save_versions.get_rna_type()
    assert rna.name == "Delete Save Versions", rna.name
    assert rna.description == "Deletes the Save Versions from the Blend File Folder", rna.description


def test_preference_definition():
    p = mod().DSV_AddonPreferences.bl_rna.properties["delete_versions_from"]
    assert p.type == 'INT'
    assert p.name == "Delete Versions From"
    assert p.description == "Skip how many Versions You Want to Keep and Delete All the Others"
    assert p.default == 0
    assert p.hard_min == 0
    assert prefs().delete_versions_from == 0
    prefs().delete_versions_from = -3
    assert prefs().delete_versions_from == 0     # clamped by min=0


def test_preferences_draw():
    calls = []
    layout = types.SimpleNamespace(prop=lambda data, name, **kw: calls.append((name, kw)))
    mod().DSV_AddonPreferences.draw(types.SimpleNamespace(layout=layout), bpy.context)
    assert calls == [("delete_versions_from", {"text": "Skip Versions"})], calls


# --- top bar -------------------------------------------------------------------

def _draw_top_bar(alignment):
    calls = []
    layout = types.SimpleNamespace(operator=lambda idname, **kw: calls.append((idname, kw)))
    header = types.SimpleNamespace(layout=layout)
    context = types.SimpleNamespace(region=types.SimpleNamespace(alignment=alignment))
    mod().draw_top_bar(header, context)
    return calls


def test_top_bar_button_in_top_region():
    assert _draw_top_bar('TOP') == [
        (OP_IDNAME, {"text": "Delete Save Versions", "icon": 'TRASH'})]


def test_top_bar_button_hidden_elsewhere():
    for alignment in ('RIGHT', 'LEFT', 'NONE', 'BOTTOM'):
        assert _draw_top_bar(alignment) == [], alignment


# --- availability --------------------------------------------------------------

def test_poll_unsaved_file():
    bpy.ops.wm.read_homefile(use_empty=True)
    assert not bpy.data.is_saved
    assert not bpy.ops.dsv.delete_save_versions.poll()


def test_poll_saved_file():
    with OpenSaved():
        assert bpy.data.is_saved
        assert bpy.ops.dsv.delete_save_versions.poll()


def test_unsaved_file_never_touches_working_directory():
    # The MFTK original had no poll: with an unsaved file, bpy.data.filepath is
    # "" and ".blend1" etc. were resolved against Blender's working directory.
    bpy.ops.wm.read_homefile(use_empty=True)
    with TempFolder(save=False) as t:
        for i in (1, 2, 3):
            touch(t.path, ".blend%d" % i)
        old_cwd = os.getcwd()
        os.chdir(t.path)
        try:
            try:
                bpy.ops.dsv.delete_save_versions()
                raise AssertionError("operator ran on an unsaved file")
            except RuntimeError:
                pass                                # poll failed, as it should
            assert mod().delete_save_versions("", 3, 0) == ([], [])
        finally:
            os.chdir(old_cwd)
        assert listing(t.path) == [".blend1", ".blend2", ".blend3"], listing(t.path)


# --- deletion logic ------------------------------------------------------------

def _versions(t, stem, n=5):
    for i in range(1, n + 1):
        touch(t.path, "%s.blend%d" % (stem, i))


def test_delete_all_versions():
    with TempFolder() as t:
        _versions(t, "work", 3)
        deleted, failed = mod().delete_save_versions(t.blend, 3, 0)
        assert failed == [], failed
        assert listing(t.path) == ["work.blend"], listing(t.path)
        assert sorted(os.path.basename(p) for p in deleted) == [
            "work.blend1", "work.blend2", "work.blend3"], deleted


def test_skip_keeps_newest_versions():
    with TempFolder() as t:
        _versions(t, "work", 3)
        mod().delete_save_versions(t.blend, 3, 1)
        assert listing(t.path) == ["work.blend", "work.blend1"], listing(t.path)


def test_skip_equal_to_save_versions_keeps_all():
    with TempFolder() as t:
        _versions(t, "work", 3)
        assert mod().delete_save_versions(t.blend, 3, 3) == ([], [])
        assert mod().delete_save_versions(t.blend, 3, 7) == ([], [])
        assert len(listing(t.path)) == 4


def test_only_up_to_save_versions():
    # Versions above Blender's "Save Versions" setting are left alone.
    with TempFolder() as t:
        _versions(t, "work", 5)
        mod().delete_save_versions(t.blend, 2, 0)
        assert listing(t.path) == ["work.blend", "work.blend3", "work.blend4", "work.blend5"], listing(t.path)


def test_save_versions_zero_deletes_nothing():
    with TempFolder() as t:
        _versions(t, "work", 2)
        assert mod().delete_save_versions(t.blend, 0, 0) == ([], [])
        assert len(listing(t.path)) == 3


def test_other_files_untouched():
    with TempFolder() as t:
        _versions(t, "work", 3)
        _versions(t, "other", 3)
        for name in ("work.blend1.bak", "work.blend11", "work_old.blend1", "notes.txt", "other.blend"):
            touch(t.path, name)
        mod().delete_save_versions(t.blend, 3, 0)
        assert listing(t.path) == sorted([
            "work.blend", "other.blend", "other.blend1", "other.blend2", "other.blend3",
            "work.blend1.bak", "work.blend11", "work_old.blend1", "notes.txt"]), listing(t.path)


def test_folder_with_version_name_untouched():
    with TempFolder() as t:
        os.mkdir(os.path.join(t.path, "work.blend2"))
        touch(t.path, "work.blend1")
        mod().delete_save_versions(t.blend, 3, 0)
        assert listing(t.path) == ["work.blend", "work.blend2"], listing(t.path)


def test_name_with_dots_and_spaces():
    with TempFolder(stem="my scene.v2") as t:
        _versions(t, "my scene.v2", 2)
        touch(t.path, "my scene.blend1")
        mod().delete_save_versions(t.blend, 2, 0)
        assert listing(t.path) == ["my scene.blend1", "my scene.v2.blend"], listing(t.path)


# --- operator, end to end -------------------------------------------------------

def _run_operator(save_versions, skip):
    bpy.context.preferences.filepaths.save_version = save_versions
    prefs().delete_versions_from = skip
    try:
        result, text = capture_output(lambda: bpy.ops.dsv.delete_save_versions())
    finally:
        prefs().delete_versions_from = 0
    return result, text


def test_operator_deletes_and_reports():
    old = bpy.context.preferences.filepaths.save_version
    try:
        with OpenSaved() as t:
            _versions(t, "work", 4)
            _versions(t, "other", 2)
            result, text = _run_operator(3, 0)
            assert result == {'FINISHED'}, result
            assert listing(t.path) == ["other.blend1", "other.blend2", "work.blend", "work.blend4"], listing(t.path)
            assert "Info: Deleted Save Versions\n" in text.replace("\r", ""), repr(text)
    finally:
        bpy.context.preferences.filepaths.save_version = old


def test_operator_with_skip_reports_kept_count():
    old = bpy.context.preferences.filepaths.save_version
    try:
        with OpenSaved() as t:
            _versions(t, "work", 3)
            result, text = _run_operator(3, 2)
            assert result == {'FINISHED'}, result
            assert listing(t.path) == ["work.blend", "work.blend1", "work.blend2"], listing(t.path)
            assert "Info: Deleted Save Versions Except First 2\n" in text.replace("\r", ""), repr(text)
    finally:
        bpy.context.preferences.filepaths.save_version = old


def test_operator_with_nothing_to_delete():
    with OpenSaved() as t:
        result, text = _run_operator(2, 0)
        assert result == {'FINISHED'}, result
        assert listing(t.path) == ["work.blend"], listing(t.path)


def test_undeletable_version_does_not_stop_the_rest():
    # Regression: a version file that can't be deleted (read-only here; also a
    # file locked by another program on Windows) raised PermissionError, the
    # operator failed with a Python error and the later versions stayed.
    old = bpy.context.preferences.filepaths.save_version
    with OpenSaved() as t:
        _versions(t, "work", 3)
        locked = os.path.join(t.path, "work.blend1")
        if os.name == "nt":
            os.chmod(locked, stat.S_IREAD)
        else:
            # POSIX: a read-only file can still be deleted; use a read-only folder.
            os.chmod(t.path, stat.S_IREAD | stat.S_IEXEC)
        try:
            result, text = _run_operator(3, 0)
        finally:
            os.chmod(t.path, stat.S_IRWXU)
            os.chmod(locked, stat.S_IREAD | stat.S_IWRITE)
            bpy.context.preferences.filepaths.save_version = old
        assert result == {'FINISHED'}, result
        text = text.replace("\r", "")
        assert "Warning: Deleted Save Versions, but could not delete work.blend1" in text, repr(text)
        left = listing(t.path)
        if os.name == "nt":
            assert left == ["work.blend", "work.blend1"], left
        else:
            assert "work.blend1" in left, left


# --- unregister (last) ---------------------------------------------------------

def test_unregister_cleans_up():
    m = mod()
    addon_utils.disable(MODULE, default_set=True)
    assert not hasattr(bpy.types, "DSV_OT_delete_save_versions")
    assert not m.DSV_AddonPreferences.is_registered
    assert m.draw_top_bar not in bpy.types.TOPBAR_HT_upper_bar._dyn_ui_initialize()
    addon_utils.enable(MODULE, default_set=True)
    assert hasattr(bpy.types, "DSV_OT_delete_save_versions")


TESTS = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]


def main():
    addon_utils.enable(MODULE, default_set=True)
    assert MODULE in sys.modules, "add-on did not load"
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS", t.__name__)
        except Exception:
            failed += 1
            print("FAIL", t.__name__)
            traceback.print_exc()
    print("%d/%d passed" % (len(TESTS) - failed, len(TESTS)))
    sys.stdout.flush()
    if failed:
        sys.exit(1)


try:
    main()
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.exit(1)
