"""
MoonRay Render Properties
Scene and material properties for MoonRay renderer
"""

import bpy
from bpy.props import (
    IntProperty, FloatProperty, BoolProperty, 
    EnumProperty, StringProperty, PointerProperty
)
from bpy.types import PropertyGroup

class MoonRayRenderSettings(PropertyGroup):
    """MoonRay Render Settings"""
    
    # Sampling
    samples: IntProperty(
        name="Samples",
        description="Number of samples per pixel",
        min=1, max=10000,
        default=128
    )
    
    max_depth: IntProperty(
        name="Max Depth",
        description="Maximum ray bounce depth",
        min=1, max=128,
        default=8
    )
    
    # Quality settings
    pixel_samples: IntProperty(
        name="Pixel Samples",
        description="Pixel samples for anti-aliasing",
        min=1, max=64,
        default=4
    )
    
    light_samples: IntProperty(
        name="Light Samples",
        description="Samples per light",
        min=1, max=256,
        default=8
    )
    
    # Denoising
    use_denoising: BoolProperty(
        name="Use Denoising",
        description="Enable OptiX denoising (if available)",
        default=False
    )
    
    # Path tracing
    use_path_guiding: BoolProperty(
        name="Path Guiding",
        description="Enable path guiding for better convergence",
        default=True
    )
    
    # Rendering mode
    render_mode: EnumProperty(
        name="Render Mode",
        description="Rendering mode",
        items=[
            ('PROGRESSIVE', "Progressive", "Progressive rendering"),
            ('BATCH', "Batch", "Batch rendering"),
            ('INTERACTIVE', "Interactive", "Interactive viewport rendering"),
        ],
        default='PROGRESSIVE'
    )
    
    # Adaptive sampling
    use_adaptive_sampling: BoolProperty(
        name="Adaptive Sampling",
        description="Use adaptive sampling to reduce noise",
        default=True
    )
    
    adaptive_threshold: FloatProperty(
        name="Adaptive Threshold",
        description="Threshold for adaptive sampling",
        min=0.0, max=1.0,
        default=0.01,
        precision=3
    )
    
    # Texturing
    texture_cache_size: IntProperty(
        name="Texture Cache Size (MB)",
        description="Texture cache size in megabytes",
        min=128, max=16384,
        default=2048
    )
    
    # Threading
    num_threads: IntProperty(
        name="Threads",
        description="Number of render threads (0 = auto)",
        min=0, max=128,
        default=0
    )
    
    # Arras distributed rendering
    use_arras: BoolProperty(
        name="Use Arras",
        description="Enable Arras distributed rendering framework",
        default=False
    )
    
    arras_session_name: StringProperty(
        name="Arras Session",
        description="Arras session name",
        default="blender_moonray"
    )


class MoonRayMaterialSettings(PropertyGroup):
    """MoonRay Material Settings"""
    
    # Material type mapping
    moonray_material_type: EnumProperty(
        name="MoonRay Material",
        description="MoonRay material shader type",
        items=[
            ('DWA_BASE', "DwaBase", "DreamWorks base material"),
            ('DWA_HAIR', "DwaHair", "DreamWorks hair material"),
            ('DWA_FABRIC', "DwaFabric", "DreamWorks fabric material"),
            ('DWA_LAYERED', "DwaLayered", "DreamWorks layered material"),
            ('USD_PREVIEW', "USD Preview Surface", "USD Preview Surface fallback"),
        ],
        default='DWA_BASE'
    )
    
    # Base color
    use_base_color_map: BoolProperty(
        name="Use Base Color Map",
        description="Use texture for base color",
        default=False
    )
    
    # Roughness
    use_roughness_map: BoolProperty(
        name="Use Roughness Map",
        description="Use texture for roughness",
        default=False
    )
    
    # Metallic
    use_metallic_map: BoolProperty(
        name="Use Metallic Map",
        description="Use texture for metallic",
        default=False
    )
    
    # Normal
    use_normal_map: BoolProperty(
        name="Use Normal Map",
        description="Use normal map",
        default=False
    )
    
    # Emission
    use_emission_map: BoolProperty(
        name="Use Emission Map",
        description="Use emission texture",
        default=False
    )


def register():
    bpy.utils.register_class(MoonRayRenderSettings)
    bpy.utils.register_class(MoonRayMaterialSettings)
    
    # Add to Scene
    bpy.types.Scene.moonray = PointerProperty(type=MoonRayRenderSettings)
    
    # Add to Material
    bpy.types.Material.moonray = PointerProperty(type=MoonRayMaterialSettings)

def unregister():
    del bpy.types.Material.moonray
    del bpy.types.Scene.moonray
    
    bpy.utils.unregister_class(MoonRayMaterialSettings)
    bpy.utils.unregister_class(MoonRayRenderSettings)
