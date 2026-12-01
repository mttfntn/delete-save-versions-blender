# SPDX-FileCopyrightText: 2026 Matteo Fontana
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Location: Top Bar

import os

import bpy


def delete_save_versions(blend_path, save_versions=1, skip_versions=0, delete_all=False):
    """Delete <name>.blend<i> files next to blend_path for i in (skip_versions, save_versions].

    With delete_all, do this for every .blend file in that folder.
    Returns the paths that were deleted.
    """
    if not blend_path:
        return []
    directory = os.path.dirname(blend_path)
    if delete_all:
        stems = [
            os.path.splitext(file_name)[0]
            for file_name in os.listdir(directory)
            if file_name.endswith(".blend")
        ]
    else:
        stems = [os.path.splitext(os.path.basename(blend_path))[0]]

    deleted = []
    for stem in stems:
        for i in range(skip_versions + 1, save_versions + 1):
            file_path = os.path.join(directory, f"{stem}.blend{i}")
            if os.path.isfile(file_path):
                os.remove(file_path)
                deleted.append(file_path)
    return deleted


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


class DSV_OT_delete_save_versions(bpy.types.Operator):
    """Deletes the Save Versions from the Blend File Folder"""

    bl_idname = "dsv.delete_save_versions"
    bl_label = "Delete Save Versions"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context):
        # Only for saved files: an unsaved file has no folder of its own.
        return bpy.data.is_saved

    def execute(self, context):
        skip = context.preferences.addons[__package__].preferences.delete_versions_from
        delete_save_versions(
            bpy.data.filepath,
            save_versions=context.preferences.filepaths.save_version,
            skip_versions=skip,
            delete_all=False,
        )
        message = "Deleted Save Versions"
        if skip != 0:
            message += f" Except First {skip}"
        self.report({"INFO"}, message)
        return {"FINISHED"}


def draw_top_bar(self, context):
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
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.TOPBAR_HT_upper_bar.append(draw_top_bar)


def unregister():
    bpy.types.TOPBAR_HT_upper_bar.remove(draw_top_bar)
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
