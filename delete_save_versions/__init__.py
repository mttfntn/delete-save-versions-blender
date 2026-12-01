# SPDX-FileCopyrightText: 2026 Matteo Fontana
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Delete Save Versions: a button in Blender's top bar that deletes the backup
copies Blender keeps next to the open file when it saves (work.blend1,
work.blend2, ...), optionally keeping the newest few.

How the parts fit together:
- delete_save_versions() does the file work and knows nothing about the UI.
- DSV_AddonPreferences holds "Delete Versions From" (shown as "Skip Versions"):
  how many of the newest versions to keep.
- DSV_OT_delete_save_versions reads Blender's "Save Versions" setting and the
  preference, calls delete_save_versions() for the open file and reports.
- draw_top_bar() puts the operator's button in the top bar (TOPBAR_HT_upper_bar).
"""

import os

import bpy


def delete_save_versions(blend_path, save_versions=1, skip_versions=0):
    """Delete the save versions of the .blend file at blend_path.

    Blender names them <name>.blend1 (newest) up to <name>.blend<N>, where N is
    Preferences > Save & Load > Save Versions. This deletes numbers
    skip_versions + 1 to save_versions that exist as files next to blend_path,
    so the newest skip_versions are kept, and numbers above save_versions are
    left alone. Does nothing for an empty path (an unsaved file).
    A file that can't be deleted (read-only, locked by another program) is
    skipped and the others are still deleted.
    Returns (deleted paths, paths that could not be deleted).
    """
    deleted = []
    failed = []
    if not blend_path:
        return deleted, failed
    directory = os.path.dirname(blend_path)
    stem = os.path.splitext(os.path.basename(blend_path))[0]

    for i in range(skip_versions + 1, save_versions + 1):
        file_path = os.path.join(directory, f"{stem}.blend{i}")
        if os.path.isfile(file_path):
            try:
                os.remove(file_path)
            except OSError:
                failed.append(file_path)
            else:
                deleted.append(file_path)
    return deleted, failed


# Add-on preferences (Edit > Preferences > Add-ons > Delete Save Versions).
class DSV_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    delete_versions_from: bpy.props.IntProperty(
        name="Delete Versions From",
        description="Skip how many Versions You Want to Keep and Delete All the Others",
        default=0,
        min=0,
    )

    def draw(self, context):
        self.layout.prop(self, "delete_versions_from", text="Skip Versions")


# The operator behind the top-bar button. No docstring: Blender would show it as
# the tooltip; bl_description is the tooltip.
class DSV_OT_delete_save_versions(bpy.types.Operator):
    bl_idname = "dsv.delete_save_versions"
    bl_label = "Delete Save Versions"
    bl_description = "Deletes the Save Versions from the Blend File Folder"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context):
        # Only for saved files. An unsaved file has an empty path, and the
        # original MFTK tool then looked for ".blend1" files in Blender's
        # working directory.
        return bpy.data.is_saved

    def execute(self, context):
        skip = context.preferences.addons[__package__].preferences.delete_versions_from
        _deleted, failed = delete_save_versions(
            bpy.data.filepath,
            save_versions=context.preferences.filepaths.save_version,
            skip_versions=skip,
        )
        message = "Deleted Save Versions"
        if skip != 0:
            message += f" Except First {skip}"
        if failed:
            names = ", ".join(os.path.basename(p) for p in failed)
            self.report({"WARNING"}, f"{message}, but could not delete {names}")
        else:
            self.report({"INFO"}, message)
        return {"FINISHED"}


def draw_top_bar(self, context):
    """Header draw function appended to TOPBAR_HT_upper_bar.

    Blender draws that header in two regions of the top bar: the main one
    (alignment TOP) and the RIGHT one. The button is only added to the TOP
    one, so it appears once.
    """
    if context.region.alignment != "TOP":
        return
    self.layout.operator(
        DSV_OT_delete_save_versions.bl_idname, text="Delete Save Versions", icon="TRASH"
    )


classes = (
    DSV_AddonPreferences,
    DSV_OT_delete_save_versions,
)


def register():
    """Register the classes and add the button to the top bar."""
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.TOPBAR_HT_upper_bar.append(draw_top_bar)


def unregister():
    """Remove the button and unregister the classes, in reverse order."""
    bpy.types.TOPBAR_HT_upper_bar.remove(draw_top_bar)
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
