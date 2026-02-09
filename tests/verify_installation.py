"""
MoonRay Installation Verification Script
Run this in Blender's Python console to verify the installation
"""

import sys
import os

def test_moonray_installation():
    """Comprehensive installation test"""
    
    print("=" * 60)
    print("MoonRay Installation Verification")
    print("=" * 60)
    print()
    
    # Test 1: Check if add-on is installed
    print("Test 1: Add-on Installation")
    print("-" * 60)
    
    try:
        import bpy
        
        # Check if add-on is enabled
        addon_name = None
        for addon in bpy.context.preferences.addons.keys():
            if 'moonray' in addon.lower():
                addon_name = addon
                break
        
        if addon_name:
            print(f"✓ Add-on found: {addon_name}")
            prefs = bpy.context.preferences.addons[addon_name].preferences
            print(f"  MoonRay Root: {prefs.moonray_root}")
            print(f"  Plugin Path: {prefs.hdmoonray_plugin_path}")
        else:
            print("✗ MoonRay add-on not enabled")
            print("  Enable it in Edit → Preferences → Add-ons")
            return False
    except Exception as e:
        print(f"✗ Error checking add-on: {e}")
        return False
    
    print()
    
    # Test 2: Check MoonRay installation
    print("Test 2: MoonRay Installation")
    print("-" * 60)
    
    moonray_root = prefs.moonray_root
    if os.path.exists(moonray_root):
        print(f"✓ MoonRay root found: {moonray_root}")
        
        # Check required directories
        required_dirs = ['lib', 'rdl2dso', 'shader_json']
        all_found = True
        
        for dir_name in required_dirs:
            dir_path = os.path.join(moonray_root, dir_name)
            if os.path.exists(dir_path):
                print(f"  ✓ {dir_name}: {dir_path}")
            else:
                print(f"  ✗ {dir_name}: NOT FOUND")
                all_found = False
        
        if not all_found:
            print("  Warning: Some MoonRay components are missing")
    else:
        print(f"✗ MoonRay root not found: {moonray_root}")
        return False
    
    print()
    
    # Test 3: Check hdMoonRay plugin
    print("Test 3: hdMoonRay Plugin")
    print("-" * 60)
    
    plugin_path = prefs.hdmoonray_plugin_path
    if plugin_path and os.path.exists(plugin_path):
        print(f"✓ Plugin found: {plugin_path}")
        
        # Check file permissions
        if os.access(plugin_path, os.R_OK):
            print("  ✓ Plugin is readable")
        else:
            print("  ✗ Plugin is not readable (check permissions)")
            
    else:
        print(f"✗ Plugin not found: {plugin_path}")
        print("  Make sure you've built hdMoonRay correctly")
        return False
    
    print()
    
    # Test 4: Check USD availability
    print("Test 4: USD/Hydra Availability")
    print("-" * 60)
    
    try:
        from pxr import Usd, UsdGeom, UsdShade
        usd_version = Usd.GetVersion()
        print(f"✓ USD is available: {usd_version}")
    except ImportError as e:
        print(f"✗ USD not available: {e}")
        return False
    
    try:
        import bl_hydra
        print("✓ bl_hydra module available")
    except ImportError:
        print("✗ bl_hydra module not available")
        print("  This is required for Hydra rendering")
        print("  Make sure you're using Blender 4.1+ with Hydra support")
        return False
    
    print()
    
    # Test 5: Check render engine registration
    print("Test 5: Render Engine Registration")
    print("-" * 60)
    
    engines = bpy.types.RenderEngine.bl_rna.children.keys()
    moonray_engines = [e for e in engines if 'MOONRAY' in e]
    
    if moonray_engines:
        print(f"✓ MoonRay engines registered: {moonray_engines}")
    else:
        print("✗ No MoonRay render engines found")
        return False
    
    print()
    
    # Test 6: Environment variables
    print("Test 6: Environment Variables")
    print("-" * 60)
    
    env_vars = {
        'MOONRAY_ROOT': moonray_root,
        'PXR_PLUGINPATH_NAME': os.path.dirname(plugin_path) if plugin_path else None,
    }
    
    for var_name, expected_value in env_vars.items():
        actual_value = os.environ.get(var_name)
        if actual_value:
            if actual_value == expected_value or expected_value is None:
                print(f"✓ {var_name}: {actual_value}")
            else:
                print(f"⚠ {var_name}: {actual_value}")
                print(f"  Expected: {expected_value}")
        else:
            print(f"✗ {var_name}: Not set")
            print(f"  Should be: {expected_value}")
    
    print()
    
    # Test 7: Try to create render engine instance
    print("Test 7: Render Engine Instantiation")
    print("-" * 60)
    
    try:
        # Try to switch to MoonRay engine
        original_engine = bpy.context.scene.render.engine
        
        if 'MOONRAY_HYDRA' in engines:
            bpy.context.scene.render.engine = 'MOONRAY_HYDRA'
            print("✓ Successfully switched to MOONRAY_HYDRA engine")
        elif 'MOONRAY' in engines:
            bpy.context.scene.render.engine = 'MOONRAY'
            print("✓ Successfully switched to MOONRAY engine")
        else:
            print("✗ No MoonRay engine available to test")
            return False
        
        # Switch back
        bpy.context.scene.render.engine = original_engine
        
    except Exception as e:
        print(f"✗ Error instantiating render engine: {e}")
        return False
    
    print()
    
    # Summary
    print("=" * 60)
    print("Installation Summary")
    print("=" * 60)
    print("✓ All tests passed!")
    print()
    print("Next steps:")
    print("1. Create a simple scene (cube + light)")
    print("2. Switch render engine to 'MoonRay (Hydra)'")
    print("3. Switch viewport shading to 'Rendered'")
    print("4. Check for progressive rendering")
    print()
    print("If viewport rendering works, try F12 for final render")
    print("=" * 60)
    
    return True


def test_simple_render():
    """Create a simple test scene and attempt to render"""
    
    import bpy
    
    print("\n" + "=" * 60)
    print("Simple Render Test")
    print("=" * 60 + "\n")
    
    # Clear existing scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Add camera
    bpy.ops.object.camera_add(location=(7, -7, 5))
    camera = bpy.context.active_object
    camera.rotation_euler = (1.1, 0, 0.785)
    bpy.context.scene.camera = camera
    
    # Add monkey
    bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 0))
    monkey = bpy.context.active_object
    
    # Add material
    mat = bpy.data.materials.new(name="MonkeyMaterial")
    mat.use_nodes = True
    monkey.data.materials.append(mat)
    
    # Configure Principled BSDF
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.8, 0.2, 0.1, 1.0)  # Red
        bsdf.inputs['Metallic'].default_value = 0.5
        bsdf.inputs['Roughness'].default_value = 0.3
    
    # Add light
    bpy.ops.object.light_add(type='AREA', location=(4, -4, 6))
    light = bpy.context.active_object
    light.data.energy = 100
    light.data.size = 2
    
    # Configure render settings
    scene = bpy.context.scene
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.render.engine = 'MOONRAY_HYDRA'  # or 'MOONRAY'
    
    # MoonRay settings
    if hasattr(scene, 'moonray'):
        scene.moonray.samples = 64
        scene.moonray.max_depth = 8
    
    print("✓ Test scene created")
    print("  Camera, monkey, light, material configured")
    print("  Render engine: MoonRay")
    print("\nTo render:")
    print("  - Press F12 for final render")
    print("  - Or switch viewport to 'Rendered' mode")
    print("=" * 60 + "\n")


# Run the test when script is executed
if __name__ == "__main__":
    success = test_moonray_installation()
    
    if success:
        print("\nWould you like to create a test scene? (Run test_simple_render())")


# For use in Blender's Python console:
# exec(open('/path/to/verify_installation.py').read())
# Or copy-paste the functions and run:
# test_moonray_installation()
# test_simple_render()
