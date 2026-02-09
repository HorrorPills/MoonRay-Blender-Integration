"""
MoonRay Utilities
Helper functions for MoonRay integration
"""

import bpy
import os
import sys

def check_moonray_installation(moonray_root):
    """
    Verify MoonRay installation is valid
    
    Returns: (bool, list) - (is_valid, missing_components)
    """
    required_paths = [
        'lib',
        'rdl2dso',
        'shader_json',
    ]
    
    missing = []
    for path in required_paths:
        full_path = os.path.join(moonray_root, path)
        if not os.path.exists(full_path):
            missing.append(path)
    
    return (len(missing) == 0, missing)


def find_hdmoonray_plugin():
    """
    Attempt to auto-detect hdMoonRay plugin location
    
    Returns: str or None - path to hdMoonRay plugin
    """
    search_paths = [
        '/opt/openmoonray/plugin/usd',
        '/usr/local/lib/usd',
        os.path.expanduser('~/openmoonray/plugin/usd'),
    ]
    
    # Also check environment variables
    if 'PXR_PLUGINPATH_NAME' in os.environ:
        search_paths.insert(0, os.environ['PXR_PLUGINPATH_NAME'])
    
    if 'MOONRAY_ROOT' in os.environ:
        moonray_root = os.environ['MOONRAY_ROOT']
        search_paths.insert(0, os.path.join(moonray_root, 'plugin', 'usd'))
    
    for search_path in search_paths:
        if not os.path.exists(search_path):
            continue
            
        # Look for hdMoonRay plugin
        for filename in ['hdMoonRay.so', 'libhdMoonRay.so', 'hdMoonRay.dylib']:
            plugin_path = os.path.join(search_path, filename)
            if os.path.exists(plugin_path):
                return plugin_path
    
    return None


def get_usd_version():
    """
    Get USD version from Blender
    
    Returns: tuple - (major, minor, patch) or None
    """
    try:
        from pxr import Usd
        version_string = Usd.GetVersion()
        # Version string is typically like "(0, 23, 11)"
        import re
        match = re.search(r'\((\d+),\s*(\d+),\s*(\d+)\)', version_string)
        if match:
            return tuple(map(int, match.groups()))
    except ImportError:
        pass
    
    return None


def check_usd_compatibility(moonray_usd_version):
    """
    Check if MoonRay's USD version is compatible with Blender's
    
    Args:
        moonray_usd_version: tuple (major, minor, patch)
    
    Returns: bool - True if compatible
    """
    blender_usd = get_usd_version()
    if not blender_usd or not moonray_usd_version:
        return None  # Cannot determine
    
    # Major and minor versions should match
    # Patch version can differ slightly
    return (blender_usd[0] == moonray_usd_version[0] and 
            blender_usd[1] == moonray_usd_version[1])


def validate_delegate_plugin(plugin_path):
    """
    Validate that the delegate plugin is properly built
    
    Returns: (bool, str) - (is_valid, error_message)
    """
    if not os.path.exists(plugin_path):
        return (False, f"Plugin not found: {plugin_path}")
    
    # Check if it's a shared library
    valid_extensions = ['.so', '.dylib', '.dll']
    if not any(plugin_path.endswith(ext) for ext in valid_extensions):
        return (False, "Plugin must be a shared library (.so, .dylib, or .dll)")
    
    # TODO: Could add more validation like checking symbols
    
    return (True, "")


def get_moonray_version(moonray_root):
    """
    Attempt to get MoonRay version
    
    Returns: str or None
    """
    # Try to read version from various sources
    version_files = [
        os.path.join(moonray_root, 'VERSION'),
        os.path.join(moonray_root, 'version.txt'),
    ]
    
    for version_file in version_files:
        if os.path.exists(version_file):
            try:
                with open(version_file, 'r') as f:
                    return f.read().strip()
            except:
                pass
    
    return None


def setup_environment_for_moonray(moonray_root):
    """
    Set up environment variables for MoonRay
    
    Args:
        moonray_root: Path to MoonRay installation
    """
    env_updates = {
        'MOONRAY_ROOT': moonray_root,
        'RDL2_DSO_PATH': os.path.join(moonray_root, 'rdl2dso'),
        'MOONRAY_CLASS_PATH': os.path.join(moonray_root, 'shader_json'),
    }
    
    for key, value in env_updates.items():
        if os.path.exists(value) or key == 'MOONRAY_ROOT':
            os.environ[key] = value
    
    # Update library paths
    lib_path = os.path.join(moonray_root, 'lib')
    if os.path.exists(lib_path):
        # Linux
        if 'LD_LIBRARY_PATH' in os.environ:
            os.environ['LD_LIBRARY_PATH'] = f"{lib_path}:{os.environ['LD_LIBRARY_PATH']}"
        else:
            os.environ['LD_LIBRARY_PATH'] = lib_path
        
        # macOS
        if sys.platform == 'darwin':
            if 'DYLD_LIBRARY_PATH' in os.environ:
                os.environ['DYLD_LIBRARY_PATH'] = f"{lib_path}:{os.environ['DYLD_LIBRARY_PATH']}"
            else:
                os.environ['DYLD_LIBRARY_PATH'] = lib_path
