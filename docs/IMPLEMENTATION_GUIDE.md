# MoonRay Hydra Delegate for Blender - Implementation Guide

## Overview

This guide walks through the complete process of integrating DreamWorks' MoonRay renderer into Blender 4.x via the USD Hydra delegate system.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Blender UI                          │
│  (Render Engine Selector, Material Panels, Viewport)       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              MoonRay Blender Add-on (Python)                │
│  • HydraRenderEngine Registration                           │
│  • Material Conversion (Principled → DwaBase)               │
│  • Scene Graph Translation                                  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Blender USD/Hydra Bridge (C++)                 │
│  • Dependency Graph Sync                                    │
│  • Hydra Render Index Management                            │
│  • Dirty Bits & Change Tracking                             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                 hdMoonRay Delegate (C++)                    │
│  • Scene Descriptor Translation                             │
│  • Render Settings Management                               │
│  • Image Buffer Handling                                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              MoonRay MCRT Engine (C++)                      │
│  • Monte Carlo Ray Tracing                                  │
│  • RDL2 Scene Description                                   │
│  • Arras Distributed Rendering (Optional)                   │
└─────────────────────────────────────────────────────────────┘
```

## Phase 1: Environment Setup & Building

### Prerequisites

**System Requirements:**
- **OS:** Linux (Ubuntu 22.04+) or macOS (12.0+)
- **Compiler:** GCC 11+ or Clang 14+
- **RAM:** 16GB minimum, 32GB recommended
- **Storage:** 50GB free space for builds

**Software Dependencies:**
- Blender 4.1+ (with USD Hydra support)
- CMake 3.23+
- Python 3.10+
- Git

### Step 1.1: Build USD (Matching Blender's Version)

**CRITICAL:** Blender bundles a specific USD version. You must build against the same version to avoid ABI incompatibilities.

For **Blender 4.1/4.2**, the bundled USD version is **23.11**.

```bash
# Clone USD
cd ~/build
git clone https://github.com/PixarAnimationStudios/USD.git
cd USD
git checkout v23.11

# Build USD
python3 build_scripts/build_usd.py \
    --no-imaging \
    --no-examples \
    --no-tutorials \
    --build-variant release \
    ~/usd-23.11

# This will take 30-60 minutes
```

**Verify USD installation:**
```bash
export USD_ROOT=~/usd-23.11
$USD_ROOT/bin/usdview --version
```

### Step 1.2: Build MoonRay

Follow the official MoonRay build guide with USD integration:

```bash
# Clone MoonRay with submodules
cd ~/build
git clone --recurse-submodules https://github.com/dreamworksanimation/openmoonray.git
cd openmoonray

# Install dependencies (Ubuntu example)
sudo apt-get install \
    libboost-all-dev \
    libtbb-dev \
    libopenexr-dev \
    libopensubdiv-dev \
    libopenvdb-dev \
    ispc

# Create build directory
mkdir build && cd build

# Configure with USD
cmake .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=~/moonray \
    -DCMAKE_PREFIX_PATH=$USD_ROOT \
    -DPYTHON_EXECUTABLE=$(which python3)

# Build (use all cores)
cmake --build . --parallel $(nproc)

# Install
cmake --install .
```

**Test MoonRay:**
```bash
export MOONRAY_ROOT=~/moonray
$MOONRAY_ROOT/bin/moonray --version
```

### Step 1.3: Build hdMoonRay Delegate

```bash
# Clone hdMoonRay
cd ~/build
git clone https://github.com/dreamworksanimation/hdMoonRay.git
cd hdMoonRay

mkdir build && cd build

# Configure
cmake .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=~/hdmoonray \
    -DCMAKE_PREFIX_PATH="$USD_ROOT;$MOONRAY_ROOT" \
    -DUSD_ROOT=$USD_ROOT \
    -DMOONRAY_ROOT=$MOONRAY_ROOT

# Build
cmake --build . --parallel $(nproc)

# Install
cmake --install .
```

**Verify the plugin:**
```bash
find ~/hdmoonray -name "hdMoonRay.so" -o -name "libhdMoonRay.so"
```

You should see the plugin path, typically:
`~/hdmoonray/plugin/usd/hdMoonRay.so`

### Step 1.4: ABI Compatibility Check

**CRITICAL STEP:** Verify library compatibility.

```bash
# Check libstdc++ version used by Blender
ldd $(which blender) | grep libstdc++

# Check libstdc++ version used by hdMoonRay
ldd ~/hdmoonray/plugin/usd/hdMoonRay.so | grep libstdc++

# These should match or be very close
```

If versions differ significantly, you may encounter crashes. Solutions:
1. Rebuild MoonRay/hdMoonRay with the same compiler as Blender
2. Use Blender's bundled libraries for linking (advanced)

## Phase 2: Blender Add-on Installation

### Step 2.1: Install the Add-on

The add-on files are in the `addon/` directory.

```bash
# Copy to Blender's add-ons directory
# Linux:
cp -r addon ~/.config/blender/4.1/scripts/addons/moonray_renderer

# macOS:
cp -r addon ~/Library/Application\ Support/Blender/4.1/scripts/addons/moonray_renderer
```

### Step 2.2: Enable the Add-on

1. Launch Blender
2. Go to **Edit → Preferences → Add-ons**
3. Search for "MoonRay"
4. Check the box to enable "Render: MoonRay Renderer"
5. Click the arrow to expand preferences

### Step 2.3: Configure Paths

In the add-on preferences:
- **MoonRay Installation Path:** `~/moonray`
- **hdMoonRay Plugin Path:** `~/hdmoonray/plugin/usd/hdMoonRay.so`

Click "Save Preferences"

### Step 2.4: Verify Installation

Check the console (Window → Toggle System Console) for:
```
MoonRay Hydra Delegate registered
✓ MoonRay root found
✓ hdMoonRay delegate found
```

If you see errors, double-check paths and permissions.

## Phase 3: Testing the Integration

### Test 1: Basic Viewport Rendering

1. Create a new scene (Delete default cube)
2. Add a Suzanne monkey (Add → Mesh → Monkey)
3. Add a light (Add → Light → Area Light)
4. In the **Render Properties** panel, change **Render Engine** to "MoonRay (Hydra)"
5. Switch viewport shading to **Rendered** (top-right sphere icon)

**Expected Result:** You should see progressive rendering in the viewport.

**Troubleshooting:**
- Black viewport: Check console for delegate loading errors
- Crash: ABI compatibility issue - see Step 1.4
- "Delegate not found": Check plugin path in preferences

### Test 2: Material Conversion

1. Select Suzanne
2. Go to **Material Properties**
3. Add a new material (if not present)
4. Ensure "Use Nodes" is enabled
5. Adjust **Principled BSDF** parameters:
   - Base Color: Change to red
   - Metallic: 0.8
   - Roughness: 0.2

**Expected Result:** Material updates appear in viewport after a brief progressive refinement.

### Test 3: Final Frame Render

1. Press **F12** to render
2. Wait for render to complete

**Expected Result:** Rendered image appears in the Image Editor.

## Phase 4: Material System Deep Dive

### Blender to MoonRay Material Mapping

| Blender Principled BSDF | MoonRay DwaBase        | Notes                    |
|-------------------------|------------------------|--------------------------|
| Base Color              | albedo                 | RGB color or texture     |
| Metallic                | metallic               | 0.0 - 1.0                |
| Roughness               | roughness              | 0.0 - 1.0                |
| Specular                | specular               | Intensity multiplier     |
| IOR                     | ior                    | Index of refraction      |
| Transmission            | transmission           | 0.0 = opaque, 1.0 = glass|
| Emission                | emission               | RGB emission color       |
| Clearcoat               | clearcoat              | Clearcoat intensity      |
| Normal                  | normal_map             | Tangent-space normal map |

### Custom Material Conversion

To extend material conversion for custom nodes:

1. Edit `material_conversion/converter.py`
2. Modify `_convert_principled_to_moonray()` method
3. Add handling for additional node types in `_traverse_for_texture()`

Example - Adding support for ColorRamp:
```python
def _traverse_for_texture(self, node, visited=None):
    # ... existing code ...
    
    if node.type == 'VALTORGB':  # ColorRamp
        # Get the input to the ColorRamp
        fac_input = node.inputs.get('Fac')
        if fac_input and fac_input.is_linked:
            linked = fac_input.links[0].from_node
            return self._traverse_for_texture(linked, visited)
    
    # ... rest of method ...
```

## Phase 5: Advanced Features

### Arras Distributed Rendering

Arras is MoonRay's distributed rendering framework for render farms.

**Enable in Add-on:**
1. Go to Render Properties → MoonRay → Distributed Rendering
2. Check "Use Arras"
3. Set session name

**Configure Arras Backend:**
```bash
# Set up Arras coordinator (typically on render farm head node)
export ARRAS_SESSION_PATH=/path/to/sessions
arras_coordinator &

# In render nodes
export MOONRAY_ROOT=~/moonray
arras_node &
```

**Benefits:**
- Multi-machine rendering
- Interactive updates across nodes
- Scalable to hundreds of cores

### Viewport Performance Optimization

**Settings to adjust for faster viewport:**
- Reduce "Samples" to 32-64
- Reduce "Max Depth" to 4
- Enable "Adaptive Sampling"
- Reduce "Pixel Samples" to 2

**Best practice:** Create a separate viewport preset and rendering preset.

### Custom Render Passes

To add custom AOVs (Arbitrary Output Variables):

1. Modify `engine.py` to register custom passes
2. Configure MoonRay to output specific channels
3. Access in Compositing nodes

Example passes:
- Normal pass
- Depth pass
- Cryptomatte (ID mattes)
- Ambient Occlusion

## Phase 6: Debugging & Troubleshooting

### Enable Debug Logging

Add to Blender startup script:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Issues

**Issue: "hdMoonRay plugin not found"**
- **Cause:** Incorrect plugin path or environment variable
- **Fix:** Verify `PXR_PLUGINPATH_NAME` environment variable
- **Test:** 
  ```bash
  echo $PXR_PLUGINPATH_NAME
  ls $PXR_PLUGINPATH_NAME/hdMoonRay.so
  ```

**Issue: Blender crashes on render**
- **Cause:** ABI incompatibility between Blender's USD and your hdMoonRay build
- **Fix:** Rebuild hdMoonRay against exact USD version Blender uses
- **Verify:** Check USD version:
  ```python
  # In Blender's Python console
  from pxr import Usd
  print(Usd.GetVersion())
  ```

**Issue: Materials appear black**
- **Cause:** Material conversion error or missing textures
- **Fix:** Check console for material warnings
- **Debug:** Export materials to JSON:
  ```python
  from moonray_renderer.material_conversion.converter import convert_all_materials, export_materials_to_file
  mats = convert_all_materials(bpy.context.scene)
  export_materials_to_file("/tmp/materials.json", mats)
  ```

**Issue: Slow viewport performance**
- **Cause:** Too many samples or complex scene
- **Fix:** Reduce render settings for viewport
- **Tip:** Use "Render Mode" → "Interactive" for viewport

### Performance Profiling

Profile rendering performance:
```bash
# Set MoonRay profiling environment variable
export MOONRAY_PROFILE=1

# Run Blender
blender &

# Profiling output will appear in terminal
```

## Phase 7: Extending the System

### Adding Custom Lights

MoonRay supports various light types. To map Blender lights:

Edit `addon/engine.py`:
```python
def _convert_light(self, light_obj):
    """Convert Blender light to MoonRay light"""
    light = light_obj.data
    
    if light.type == 'POINT':
        return {'type': 'SphereLight', 'radius': light.shadow_soft_size}
    elif light.type == 'AREA':
        return {'type': 'RectLight', 'width': light.size, 'height': light.size_y}
    elif light.type == 'SUN':
        return {'type': 'DistantLight', 'angle': light.angle}
    elif light.type == 'SPOT':
        return {'type': 'SpotLight', 'cone_angle': light.spot_size}
```

### Custom Shaders

To support custom MoonRay shaders:

1. Create RDL2 shader definition
2. Add to material converter
3. Create Blender node group as proxy

Example - DwaHair shader:
```python
# In converter.py
def _convert_to_dwa_hair(self, material):
    """Convert to MoonRay DwaHair shader"""
    return {
        'type': 'DwaHair',
        'parameters': {
            'hair_color': [0.5, 0.3, 0.1],
            'hair_roughness': 0.3,
            'hair_shift': 5.0,
        }
    }
```

## Next Steps

1. **Optimize for Production:**
   - Set up render farm with Arras
   - Create material library
   - Develop studio pipeline tools

2. **Advanced Features:**
   - Deep compositing integration
   - Cryptomatte support
   - Alembic caching for complex scenes

3. **Community Contribution:**
   - Share add-on improvements
   - Report issues to DreamWorks Animation
   - Create tutorials and documentation

## Resources

- **MoonRay Documentation:** https://docs.openmoonray.org
- **USD Documentation:** https://openusd.org/release/index.html
- **Blender Hydra Docs:** https://projects.blender.org/blender/blender/wiki/USD-Hydra-Design
- **Hydra Overview:** https://graphics.pixar.com/usd/release/wp_usdhydra.html

## Support

For issues specific to this integration:
- Check the troubleshooting section
- Review console logs
- Test with minimal scenes first

For MoonRay issues:
- GitHub: https://github.com/dreamworksanimation/openmoonray/issues

For Blender USD/Hydra issues:
- Blender Chat: https://blender.chat (USD channel)
