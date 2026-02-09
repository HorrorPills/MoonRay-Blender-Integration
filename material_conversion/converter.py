"""
Material Conversion: Blender to MoonRay
Translates Blender Principled BSDF to MoonRay DwaBase and USD materials
"""

import bpy
from mathutils import Vector, Color

class MaterialConverter:
    """Convert Blender materials to MoonRay-compatible USD materials"""
    
    def __init__(self):
        self.texture_cache = {}
    
    def convert_material(self, blender_material):
        """
        Convert a Blender material to USD Shade representation
        
        Args:
            blender_material: bpy.types.Material
            
        Returns:
            dict: USD material description
        """
        if not blender_material.use_nodes:
            return self._convert_legacy_material(blender_material)
        
        # Find the Principled BSDF node
        principled = self._find_principled_bsdf(blender_material)
        if principled:
            return self._convert_principled_to_moonray(blender_material, principled)
        
        # Fallback to basic material
        return self._create_fallback_material(blender_material)
    
    def _find_principled_bsdf(self, material):
        """Find Principled BSDF node in material"""
        if not material.node_tree:
            return None
        
        for node in material.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                return node
        
        return None
    
    def _convert_principled_to_moonray(self, material, principled):
        """
        Convert Principled BSDF to MoonRay DwaBase material
        
        MoonRay's DwaBase material parameters:
        - albedo: Base color
        - roughness: Roughness
        - metallic: Metalness
        - specular: Specular intensity
        - specular_tint: Specular tint
        - anisotropy: Anisotropic reflection
        - clearcoat: Clearcoat layer
        - clearcoat_roughness: Clearcoat roughness
        - transmission: Transmission/transparency
        - ior: Index of refraction
        """
        
        usd_material = {
            'type': 'DwaBase',
            'name': material.name,
            'parameters': {}
        }
        
        params = usd_material['parameters']
        
        # Base Color -> albedo
        base_color_input = principled.inputs['Base Color']
        if base_color_input.is_linked:
            # Has texture connection
            params['albedo'] = self._get_texture_path(base_color_input)
            params['albedo_is_texture'] = True
        else:
            # Constant color
            color = base_color_input.default_value
            params['albedo'] = [color[0], color[1], color[2]]
            params['albedo_is_texture'] = False
        
        # Metallic
        metallic_input = principled.inputs['Metallic']
        if metallic_input.is_linked:
            params['metallic'] = self._get_texture_path(metallic_input)
            params['metallic_is_texture'] = True
        else:
            params['metallic'] = metallic_input.default_value
            params['metallic_is_texture'] = False
        
        # Roughness
        roughness_input = principled.inputs['Roughness']
        if roughness_input.is_linked:
            params['roughness'] = self._get_texture_path(roughness_input)
            params['roughness_is_texture'] = True
        else:
            params['roughness'] = roughness_input.default_value
            params['roughness_is_texture'] = False
        
        # Specular
        if 'Specular IOR Level' in principled.inputs:
            # Blender 4.x
            specular = principled.inputs['Specular IOR Level'].default_value
        else:
            # Blender 3.x
            specular = principled.inputs.get('Specular', principled.inputs[4]).default_value
        params['specular'] = specular
        
        # IOR
        ior_input = principled.inputs.get('IOR')
        if ior_input:
            params['ior'] = ior_input.default_value
        else:
            params['ior'] = 1.45  # Default
        
        # Transmission
        transmission_input = principled.inputs.get('Transmission Weight') or principled.inputs.get('Transmission')
        if transmission_input:
            params['transmission'] = transmission_input.default_value
        
        # Emission
        emission_input = principled.inputs.get('Emission Color')
        emission_strength = principled.inputs.get('Emission Strength')
        if emission_input and emission_strength:
            if emission_strength.default_value > 0.0:
                emission_color = emission_input.default_value
                strength = emission_strength.default_value
                params['emission'] = [
                    emission_color[0] * strength,
                    emission_color[1] * strength,
                    emission_color[2] * strength
                ]
        
        # Clearcoat
        clearcoat_input = principled.inputs.get('Coat Weight') or principled.inputs.get('Clearcoat')
        if clearcoat_input:
            params['clearcoat'] = clearcoat_input.default_value
        
        clearcoat_roughness_input = principled.inputs.get('Coat Roughness') or principled.inputs.get('Clearcoat Roughness')
        if clearcoat_roughness_input:
            params['clearcoat_roughness'] = clearcoat_roughness_input.default_value
        
        # Anisotropy
        aniso_input = principled.inputs.get('Anisotropic')
        if aniso_input:
            params['anisotropy'] = aniso_input.default_value
        
        # Normal Map
        normal_map = self._find_normal_map(principled)
        if normal_map:
            params['normal_map'] = normal_map
            params['has_normal_map'] = True
        
        return usd_material
    
    def _get_texture_path(self, socket):
        """Extract texture path from connected socket"""
        if not socket.is_linked:
            return None
        
        linked_node = socket.links[0].from_node
        
        # Handle Image Texture node
        if linked_node.type == 'TEX_IMAGE':
            if linked_node.image and linked_node.image.filepath:
                return bpy.path.abspath(linked_node.image.filepath)
        
        # Handle other texture nodes through ColorRamp, etc.
        # Traverse back to find Image Texture
        return self._traverse_for_texture(linked_node)
    
    def _traverse_for_texture(self, node, visited=None):
        """Recursively traverse node tree to find texture"""
        if visited is None:
            visited = set()
        
        if node in visited:
            return None
        visited.add(node)
        
        if node.type == 'TEX_IMAGE':
            if node.image and node.image.filepath:
                return bpy.path.abspath(node.image.filepath)
        
        # Check inputs
        for input_socket in node.inputs:
            if input_socket.is_linked:
                linked_node = input_socket.links[0].from_node
                result = self._traverse_for_texture(linked_node, visited)
                if result:
                    return result
        
        return None
    
    def _find_normal_map(self, principled):
        """Find normal map connected to Principled BSDF"""
        normal_input = principled.inputs.get('Normal')
        if not normal_input or not normal_input.is_linked:
            return None
        
        linked_node = normal_input.links[0].from_node
        
        # Should be Normal Map node
        if linked_node.type == 'NORMAL_MAP':
            color_input = linked_node.inputs.get('Color')
            if color_input and color_input.is_linked:
                return self._get_texture_path(color_input)
        
        return None
    
    def _convert_legacy_material(self, material):
        """Convert non-node material"""
        return {
            'type': 'UsdPreviewSurface',
            'name': material.name,
            'parameters': {
                'diffuseColor': list(material.diffuse_color[:3]),
                'roughness': 0.5,
                'metallic': 0.0,
            }
        }
    
    def _create_fallback_material(self, material):
        """Create fallback USD Preview Surface"""
        return {
            'type': 'UsdPreviewSurface',
            'name': material.name,
            'parameters': {
                'diffuseColor': [0.8, 0.8, 0.8],
                'roughness': 0.5,
                'metallic': 0.0,
            }
        }
    
    def export_to_usd_material(self, material_dict):
        """
        Convert material dictionary to USD representation
        
        This would typically use pxr.Usd to create actual USD material
        For now, returns a formatted dictionary
        """
        usd_repr = {
            'typeName': 'Material',
            'name': material_dict['name'],
            'shaders': []
        }
        
        if material_dict['type'] == 'DwaBase':
            shader = {
                'typeName': 'Shader',
                'id': 'moonray:DwaBase',
                'inputs': {}
            }
            
            for param, value in material_dict['parameters'].items():
                shader['inputs'][param] = {
                    'value': value
                }
            
            usd_repr['shaders'].append(shader)
        
        elif material_dict['type'] == 'UsdPreviewSurface':
            shader = {
                'typeName': 'Shader',
                'id': 'UsdPreviewSurface',
                'inputs': {}
            }
            
            for param, value in material_dict['parameters'].items():
                shader['inputs'][param] = {
                    'value': value
                }
            
            usd_repr['shaders'].append(shader)
        
        return usd_repr


def convert_all_materials(scene):
    """
    Convert all materials in a scene
    
    Args:
        scene: bpy.types.Scene
        
    Returns:
        dict: Material name -> converted material
    """
    converter = MaterialConverter()
    converted = {}
    
    for material in bpy.data.materials:
        if material.users > 0:  # Only convert used materials
            converted[material.name] = converter.convert_material(material)
    
    return converted


# Example usage function
def export_materials_to_file(output_path, materials_dict):
    """Export materials to a JSON file for debugging"""
    import json
    
    with open(output_path, 'w') as f:
        json.dump(materials_dict, f, indent=2)
    
    print(f"Exported {len(materials_dict)} materials to {output_path}")
