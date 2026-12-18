"""Mint Asset Browser Blender extension entrypoint."""

from .ui import register, unregister

bl_info = {
    "name": "Mint Asset Browser",
    "author": "Mint",
    "version": (0, 2, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Mint",
    "description": "Import 8,500+ free CC0 3D models and your Mint AI assets",
    "category": "Import-Export",
}
