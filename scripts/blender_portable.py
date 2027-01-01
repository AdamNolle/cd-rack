"""Keep Blender's file browser and render metadata independent of the build machine."""

import bpy


def portable_scene():
    bpy.context.scene.render.use_stamp_filename = False
    bpy.context.scene.render.use_stamp_hostname = False
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    # Blender saves the full fixed-size field, including bytes past NUL.
                    space.params.directory = b"//" + b" " * 1021
                    space.params.directory = b"//"
