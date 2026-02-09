"""
MoonRay Hydra Delegate for Blender
DreamWorks Animation's MoonRay renderer integration via USD Hydra
"""

bl_info = {
    "name": "MoonRay Renderer",
    "author": "Your Name",
    "version": (0, 1, 0),
    "blender": (4, 1, 0),
    "location": "Render > Render Engine > MoonRay",
    "description": "DreamWorks MoonRay renderer via USD Hydra delegate",
    "warning": "Experimental - Requires hdMoonRay delegate build",
    "doc_url": "https://docs.openmoonray.org",
    "category": "Render",
}

import bpy
from bpy.types import AddonPreferences
from bpy.props import StringProperty, BoolProperty, EnumProperty, IntProperty, FloatProperty
import os
import sys

# Import our modules
from . import engine
from . import properties
from . import ui
from . import utils

class MoonRayPreferences(AddonPreferences):
    bl_idname = __name__

    moonray_root: StringProperty(
        name="MoonRay Installation Path",
        description="Path to MoonRay installation root directory",
        default="/opt/openmoonray",
        subtype='DIR_PATH'
    )
    
    hdmoonray_plugin_path: StringProperty(
        name="hdMoonRay Plugin Path",
        description="Path to hdMoonRay.so delegate plugin",
        default="",
        subtype='FILE_PATH'
    )
    
    enable_arras: BoolProperty(
        name="Enable Arras",
        description="Enable Arras framework for distributed rendering",
        default=False
    )
    
    auto_detect_paths: BoolProperty(
        name="Auto-detect Paths",
        description="Automatically detect MoonRay installation",
        default=True
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "moonray_root")
        layout.prop(self, "hdmoonray_plugin_path")
        layout.prop(self, "enable_arras")
        layout.prop(self, "auto_detect_paths")
        
        # Validation
        box = layout.box()
        box.label(text="Installation Status:", icon='INFO')
        
        if os.path.exists(self.moonray_root):
            box.label(text="✓ MoonRay root found", icon='CHECKMARK')
        else:
            box.label(text="✗ MoonRay root not found", icon='ERROR')
        
        if self.hdmoonray_plugin_path and os.path.exists(self.hdmoonray_plugin_path):
            box.label(text="✓ hdMoonRay delegate found", icon='CHECKMARK')
        else:
            box.label(text="✗ hdMoonRay delegate not found", icon='ERROR')


classes = (
    MoonRayPreferences,
)

def register():
    # Register preferences first
    for cls in classes:
        bpy.utils.register_class(cls)
    
    # Register submodules
    properties.register()
    engine.register()
    ui.register()
    
    print("MoonRay Hydra Delegate registered")

def unregister():
    # Unregister in reverse order
    ui.unregister()
    engine.unregister()
    properties.unregister()
    
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    
    print("MoonRay Hydra Delegate unregistered")

if __name__ == "__main__":
    register()
