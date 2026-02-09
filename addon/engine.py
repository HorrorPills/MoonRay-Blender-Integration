"""
MoonRay Hydra Render Engine Implementation
Connects Blender's HydraRenderEngine API to hdMoonRay delegate
"""

import bpy
from bpy.types import RenderEngine
import os
import sys

class MoonRayRenderEngine(RenderEngine):
    """MoonRay Render Engine using USD Hydra"""
    
    bl_idname = 'MOONRAY'
    bl_label = 'MoonRay'
    bl_use_preview = True
    bl_use_gpu_context = False
    bl_use_shading_nodes_custom = False
    
    # Hydra delegate configuration
    bl_delegate_id = 'HdMoonRayRendererPlugin'
    
    # Supported render passes
    bl_use_postprocess = True
    bl_use_eevee_viewport = False
    
    def __init__(self):
        super().__init__()
        self.session = None
        self._setup_environment()
    
    def _setup_environment(self):
        """Configure environment for MoonRay"""
        addon_prefs = bpy.context.preferences.addons[__package__.split('.')[0]].preferences
        
        moonray_root = addon_prefs.moonray_root
        if not os.path.exists(moonray_root):
            print(f"WARNING: MoonRay root not found: {moonray_root}")
            return
        
        # Set up environment variables
        env_vars = {
            'MOONRAY_ROOT': moonray_root,
            'RDL2_DSO_PATH': os.path.join(moonray_root, 'rdl2dso'),
            'MOONRAY_CLASS_PATH': os.path.join(moonray_root, 'shader_json'),
        }
        
        # Add to library path
        lib_path = os.path.join(moonray_root, 'lib')
        if 'LD_LIBRARY_PATH' in os.environ:
            os.environ['LD_LIBRARY_PATH'] = f"{lib_path}:{os.environ['LD_LIBRARY_PATH']}"
        else:
            os.environ['LD_LIBRARY_PATH'] = lib_path
        
        # macOS
        if 'DYLD_LIBRARY_PATH' in os.environ:
            os.environ['DYLD_LIBRARY_PATH'] = f"{lib_path}:{os.environ['DYLD_LIBRARY_PATH']}"
        else:
            os.environ['DYLD_LIBRARY_PATH'] = lib_path
        
        for key, value in env_vars.items():
            os.environ[key] = value
        
        # Set plugin path if specified
        if addon_prefs.hdmoonray_plugin_path:
            os.environ['PXR_PLUGINPATH_NAME'] = os.path.dirname(addon_prefs.hdmoonray_plugin_path)
    
    def update(self, data, depsgraph):
        """Handle scene updates"""
        pass
    
    def render(self, depsgraph):
        """Final render method"""
        scene = depsgraph.scene
        scale = scene.render.resolution_percentage / 100.0
        size_x = int(scene.render.resolution_x * scale)
        size_y = int(scene.render.resolution_y * scale)
        
        # Initialize render result
        result = self.begin_result(0, 0, size_x, size_y)
        
        if result:
            # This is where Hydra rendering happens
            # The actual rendering is delegated to the Hydra render delegate
            
            # For now, create a placeholder
            layer = result.layers[0]
            passes = layer.passes
            
            # The actual rendering will be done by Hydra delegate
            # which should update these buffers
            
            self.end_result(result)
    
    def view_update(self, context, depsgraph):
        """Viewport render update"""
        # This is called when viewport needs updating
        # Hydra handles the actual rendering
        pass
    
    def view_draw(self, context, depsgraph):
        """Viewport render draw"""
        # Hydra delegate handles drawing
        pass


# Hydra render engine integration
# This is the newer Blender 4.x approach
try:
    from bl_hydra import HydraRenderEngine
    
    class MoonRayHydraEngine(HydraRenderEngine):
        """MoonRay Hydra Render Engine - Modern Blender 4.x API"""
        
        bl_idname = 'MOONRAY_HYDRA'
        bl_label = 'MoonRay (Hydra)'
        bl_use_preview = True
        
        # Critical: This must match the plugin name registered by hdMoonRay
        # Check hdMoonRay/src/hdMoonRay/rendererPlugin.cpp for exact name
        delegate_id = 'HdMoonRayRendererPlugin'
        
        @classmethod
        def register_delegate(cls):
            """Register the Hydra delegate"""
            import bl_hydra
            
            addon_prefs = bpy.context.preferences.addons[__package__.split('.')[0]].preferences
            
            # Add plugin search path
            if addon_prefs.hdmoonray_plugin_path:
                plugin_dir = os.path.dirname(addon_prefs.hdmoonray_plugin_path)
                bl_hydra.register_plugins_path(plugin_dir)
            
            # Also check standard USD plugin paths
            moonray_root = addon_prefs.moonray_root
            if os.path.exists(moonray_root):
                plugin_path = os.path.join(moonray_root, 'plugin', 'usd')
                if os.path.exists(plugin_path):
                    bl_hydra.register_plugins_path(plugin_path)
        
        def get_render_settings(self, engine_type):
            """Return MoonRay-specific render settings"""
            return {
                'delegate_id': self.delegate_id,
                'renderer_percent_done': 0.0,
            }
    
    HYDRA_AVAILABLE = True
    
except ImportError:
    print("WARNING: bl_hydra module not available. Hydra rendering will not work.")
    print("Make sure you're using Blender 4.1+ with Hydra support enabled.")
    HYDRA_AVAILABLE = False
    MoonRayHydraEngine = None


def register():
    """Register render engines"""
    bpy.utils.register_class(MoonRayRenderEngine)
    
    if HYDRA_AVAILABLE and MoonRayHydraEngine:
        try:
            bpy.utils.register_class(MoonRayHydraEngine)
            MoonRayHydraEngine.register_delegate()
            print("MoonRay Hydra delegate registered successfully")
        except Exception as e:
            print(f"Failed to register MoonRay Hydra engine: {e}")
            print("Falling back to basic render engine")

def unregister():
    """Unregister render engines"""
    if HYDRA_AVAILABLE and MoonRayHydraEngine:
        try:
            bpy.utils.unregister_class(MoonRayHydraEngine)
        except:
            pass
    
    bpy.utils.unregister_class(MoonRayRenderEngine)
