"""
MoonRay UI Panels
UI elements for MoonRay render settings
"""

import bpy
from bpy.types import Panel

class MOONRAY_PT_render_settings(Panel):
    """MoonRay Render Settings Panel"""
    bl_label = "Sampling"
    bl_idname = "MOONRAY_PT_render_settings"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "render"
    COMPAT_ENGINES = {'MOONRAY', 'MOONRAY_HYDRA'}

    @classmethod
    def poll(cls, context):
        return context.engine in cls.COMPAT_ENGINES

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False
        
        scene = context.scene
        moonray = scene.moonray
        
        col = layout.column(align=True)
        col.prop(moonray, "samples")
        col.prop(moonray, "max_depth")
        
        layout.separator()
        
        col = layout.column(align=True)
        col.prop(moonray, "pixel_samples")
        col.prop(moonray, "light_samples")


class MOONRAY_PT_adaptive_sampling(Panel):
    """MoonRay Adaptive Sampling Panel"""
    bl_label = "Adaptive Sampling"
    bl_idname = "MOONRAY_PT_adaptive_sampling"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "render"
    bl_parent_id = "MOONRAY_PT_render_settings"
    COMPAT_ENGINES = {'MOONRAY', 'MOONRAY_HYDRA'}

    @classmethod
    def poll(cls, context):
        return context.engine in cls.COMPAT_ENGINES

    def draw_header(self, context):
        moonray = context.scene.moonray
        self.layout.prop(moonray, "use_adaptive_sampling", text="")

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        
        moonray = context.scene.moonray
        layout.active = moonray.use_adaptive_sampling
        
        layout.prop(moonray, "adaptive_threshold")


class MOONRAY_PT_performance(Panel):
    """MoonRay Performance Settings Panel"""
    bl_label = "Performance"
    bl_idname = "MOONRAY_PT_performance"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "render"
    COMPAT_ENGINES = {'MOONRAY', 'MOONRAY_HYDRA'}

    @classmethod
    def poll(cls, context):
        return context.engine in cls.COMPAT_ENGINES

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        
        moonray = context.scene.moonray
        
        layout.prop(moonray, "num_threads")
        layout.prop(moonray, "texture_cache_size")
        layout.prop(moonray, "use_path_guiding")
        layout.prop(moonray, "use_denoising")


class MOONRAY_PT_distributed(Panel):
    """MoonRay Distributed Rendering Panel"""
    bl_label = "Distributed Rendering (Arras)"
    bl_idname = "MOONRAY_PT_distributed"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "render"
    COMPAT_ENGINES = {'MOONRAY', 'MOONRAY_HYDRA'}

    @classmethod
    def poll(cls, context):
        return context.engine in cls.COMPAT_ENGINES

    def draw_header(self, context):
        moonray = context.scene.moonray
        self.layout.prop(moonray, "use_arras", text="")

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        
        moonray = context.scene.moonray
        layout.active = moonray.use_arras
        
        layout.prop(moonray, "arras_session_name")


class MOONRAY_PT_material_settings(Panel):
    """MoonRay Material Settings Panel"""
    bl_label = "MoonRay Material"
    bl_idname = "MOONRAY_PT_material_settings"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "material"
    COMPAT_ENGINES = {'MOONRAY', 'MOONRAY_HYDRA'}

    @classmethod
    def poll(cls, context):
        return (context.material and context.engine in cls.COMPAT_ENGINES)

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        
        mat = context.material
        moonray_mat = mat.moonray
        
        layout.prop(moonray_mat, "moonray_material_type")
        
        layout.separator()
        
        col = layout.column(align=True)
        col.prop(moonray_mat, "use_base_color_map")
        col.prop(moonray_mat, "use_roughness_map")
        col.prop(moonray_mat, "use_metallic_map")
        col.prop(moonray_mat, "use_normal_map")
        col.prop(moonray_mat, "use_emission_map")


classes = (
    MOONRAY_PT_render_settings,
    MOONRAY_PT_adaptive_sampling,
    MOONRAY_PT_performance,
    MOONRAY_PT_distributed,
    MOONRAY_PT_material_settings,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
