# Common Issues and Solutions

## Build-Time Issues

### Issue: USD build fails with "Could not find Python"

**Symptom:**
```
CMake Error: Could not find Python
```

**Solution:**
```bash
# Explicitly specify Python
python3 build_scripts/build_usd.py \
    --python-executable=$(which python3) \
    ~/usd-23.11
```

---

### Issue: MoonRay build fails with TBB errors

**Symptom:**
```
fatal error: tbb/tbb.h: No such file or directory
```

**Solution:**
```bash
# Ubuntu
sudo apt-get install libtbb-dev

# macOS
brew install tbb

# Then specify TBB root
cmake .. -DTBB_ROOT_DIR=/usr/local
```

---

### Issue: OpenVDB version mismatch

**Symptom:**
```
OpenVDB version X.Y.Z found, but version >= 9.0.0 required
```

**Solution:**
```bash
# Build OpenVDB from source
git clone https://github.com/AcademySoftwareFoundation/openvdb.git
cd openvdb
git checkout v9.0.0
mkdir build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=~/openvdb
cmake --build . && cmake --install .

# Point MoonRay to it
cmake .. -DOPENVDB_ROOT=~/openvdb
```

---

### Issue: ISPC not found

**Symptom:**
```
Could NOT find ISPC
```

**Solution:**
```bash
# Ubuntu - download from GitHub releases
wget https://github.com/ispc/ispc/releases/download/v1.20.0/ispc-v1.20.0-linux.tar.gz
tar xzf ispc-v1.20.0-linux.tar.gz
sudo cp ispc-v1.20.0-linux/bin/ispc /usr/local/bin/

# macOS
brew install ispc

# Verify
ispc --version
```

---

### Issue: hdMoonRay build cannot find MoonRay

**Symptom:**
```
CMake Error: Could not find MoonRay
```

**Solution:**
```bash
# Set environment variable before cmake
export MOONRAY_ROOT=~/moonray

# Or specify in cmake command
cmake .. -DMOONRAY_ROOT=~/moonray

# Verify MoonRay installation
ls $MOONRAY_ROOT/lib/libmoonray*.so
```

---

## Runtime Issues

### Issue: "hdMoonRay plugin not found" in Blender

**Symptom:**
Console shows:
```
Error: hdMoonRay delegate not found
```

**Solutions:**

**Solution 1 - Environment Variable:**
```bash
# Set before launching Blender
export PXR_PLUGINPATH_NAME=~/hdmoonray/plugin/usd
blender &
```

**Solution 2 - Add-on Configuration:**
1. Edit → Preferences → Add-ons → MoonRay
2. Set "hdMoonRay Plugin Path" to full path:
   `/home/user/hdmoonray/plugin/usd/hdMoonRay.so`

**Solution 3 - Verify File Exists:**
```bash
find ~/hdmoonray -name "*.so" -o -name "*.dylib"
```

---

### Issue: Blender crashes when switching to MoonRay

**Symptom:**
Blender immediately crashes or freezes when selecting MoonRay render engine.

**Cause:** ABI incompatibility between Blender's USD and your hdMoonRay build.

**Diagnosis:**
```python
# In Blender's Python console
from pxr import Usd
print(Usd.GetVersion())  # Should be (0, 23, 11) for Blender 4.1/4.2
```

**Solution 1 - Rebuild USD:**
```bash
# Build exact USD version Blender uses
cd ~/build/USD
git checkout v23.11  # Match Blender's version
python3 build_scripts/build_usd.py ~/usd-23.11-rebuild

# Rebuild everything
# ... (repeat build steps)
```

**Solution 2 - Check GCC Version:**
```bash
# Check what Blender was compiled with
ldd $(which blender) | grep libstdc++

# Use same compiler
export CC=gcc-11
export CXX=g++-11
# Then rebuild
```

---

### Issue: Black viewport / No rendering

**Symptom:**
Viewport stays black when switched to Rendered mode.

**Diagnosis:**
```bash
# Check Blender console output
# Look for errors like:
# "No lights in scene"
# "Camera not found"
# "Material conversion failed"
```

**Solutions:**

**Solution 1 - Add Lights:**
```python
# In Blender
import bpy
bpy.ops.object.light_add(type='AREA', location=(5, -5, 5))
```

**Solution 2 - Check Camera:**
```python
# Verify camera exists
scene = bpy.context.scene
if not scene.camera:
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.active_object
```

**Solution 3 - Reset Materials:**
- Select object
- Material Properties → Remove all materials
- Add new material
- Ensure "Use Nodes" is enabled

**Solution 4 - Check Delegate Loading:**
```python
# In Blender console
import bl_hydra
print(bl_hydra.get_available_renderers())
# Should include 'HdMoonRayRendererPlugin'
```

---

### Issue: "Symbol not found" or "Undefined symbol" errors

**Symptom:**
```
OSError: dlopen: undefined symbol: _ZN3pxr...
```

**Cause:** Library version mismatch or missing library in LD_LIBRARY_PATH.

**Solution:**
```bash
# Set library paths before launching Blender
export LD_LIBRARY_PATH=$HOME/moonray/lib:$HOME/usd-23.11/lib:$LD_LIBRARY_PATH
export DYLD_LIBRARY_PATH=$HOME/moonray/lib:$HOME/usd-23.11/lib:$DYLD_LIBRARY_PATH  # macOS

blender &
```

**Create wrapper script:**
```bash
#!/bin/bash
# launch_blender_moonray.sh

export MOONRAY_ROOT=$HOME/moonray
export USD_ROOT=$HOME/usd-23.11
export PXR_PLUGINPATH_NAME=$HOME/hdmoonray/plugin/usd

export LD_LIBRARY_PATH=$MOONRAY_ROOT/lib:$USD_ROOT/lib:$LD_LIBRARY_PATH
export DYLD_LIBRARY_PATH=$MOONRAY_ROOT/lib:$USD_ROOT/lib:$DYLD_LIBRARY_PATH

blender "$@"
```

---

### Issue: Materials appear completely white or black

**Symptom:**
Objects render but materials look wrong - either all white or all black.

**Cause:** Material conversion error or missing shader parameters.

**Solution 1 - Debug Material Conversion:**
```python
# In Blender console
from moonray_renderer.material_conversion.converter import convert_all_materials, export_materials_to_file

materials = convert_all_materials(bpy.context.scene)
export_materials_to_file("/tmp/moonray_materials.json", materials)

# Check /tmp/moonray_materials.json for errors
```

**Solution 2 - Simplify Material:**
- Use only Principled BSDF node
- Disconnect all texture inputs temporarily
- Set simple constant values:
  - Base Color: (0.8, 0.2, 0.1)
  - Roughness: 0.5
  - Metallic: 0.0

**Solution 3 - Check for NaN Values:**
- Ensure no inputs have NaN or Inf values
- Check IOR is reasonable (1.0-2.5)
- Roughness should be 0.0-1.0

---

### Issue: Extremely slow rendering

**Symptom:**
Viewport updates take minutes, or render never completes.

**Solutions:**

**Solution 1 - Reduce Sample Count:**
- Render Properties → MoonRay → Sampling
- Set "Samples" to 32 (for testing)
- Set "Max Depth" to 4

**Solution 2 - Reduce Resolution:**
```python
# Temporarily reduce viewport resolution
bpy.context.scene.render.resolution_percentage = 25
```

**Solution 3 - Disable Features:**
- Turn off "Path Guiding" initially
- Disable "Denoising"
- Reduce "Light Samples" to 1

**Solution 4 - Check for Infinite Loops:**
- Avoid fully reflective materials (Roughness = 0.0) with high max depth
- Check for opposing mirrors
- Verify no transparent materials with Transmission = 1.0 and Roughness = 0.0

---

### Issue: Textures not loading

**Symptom:**
Materials with textures appear as solid colors.

**Solution 1 - Verify Paths:**
```python
# Check texture paths are absolute
import bpy
for mat in bpy.data.materials:
    if mat.use_nodes:
        for node in mat.node_tree.nodes:
            if node.type == 'TEX_IMAGE':
                if node.image:
                    print(f"Texture: {node.image.filepath}")
                    # Should be absolute path like /home/user/textures/color.png
```

**Solution 2 - Pack Images:**
- File → External Data → Pack Resources
- This embeds textures in .blend file

**Solution 3 - Check Format:**
- MoonRay supports: PNG, JPEG, EXR, TIFF
- Convert if needed:
  ```bash
  convert input.bmp output.png
  ```

---

## macOS-Specific Issues

### Issue: "Library not loaded" dylib errors

**Symptom:**
```
dyld: Library not loaded: @rpath/libusd_ms.dylib
Reason: image not found
```

**Solution:**
```bash
# Use install_name_tool to fix library paths
install_name_tool -add_rpath ~/usd-23.11/lib ~/hdmoonray/plugin/usd/hdMoonRay.dylib
install_name_tool -add_rpath ~/moonray/lib ~/hdmoonray/plugin/usd/hdMoonRay.dylib

# Or set DYLD_LIBRARY_PATH
export DYLD_LIBRARY_PATH=~/usd-23.11/lib:~/moonray/lib:$DYLD_LIBRARY_PATH
```

---

### Issue: Code signing issues on Apple Silicon

**Symptom:**
```
"hdMoonRay.dylib" cannot be opened because the developer cannot be verified
```

**Solution:**
```bash
# Remove quarantine attribute
xattr -d com.apple.quarantine ~/hdmoonray/plugin/usd/hdMoonRay.dylib

# Or allow in System Preferences → Security & Privacy
```

---

## Performance Optimization

### Issue: First render is very slow

**Symptom:**
First render after launching Blender takes much longer than subsequent renders.

**Cause:** Shader compilation cache warming up.

**Solution:**
- This is expected behavior
- Create a startup scene with representative materials
- Render once to warm cache
- Cache persists across Blender sessions

---

### Issue: Viewport navigation is laggy during rendering

**Symptom:**
Moving viewport camera while rendering causes stuttering.

**Solution:**
- This is a known limitation of progressive rendering
- Pause rendering during camera moves (press ESC)
- Reduce sample count for viewport
- Use "Interactive" render mode

---

## Material Conversion Issues

### Issue: Node group not converting

**Symptom:**
Custom node groups appear as UsdPreviewSurface fallback.

**Cause:** Converter doesn't traverse into node groups.

**Temporary Solution:**
- Ungroup custom node groups (Ctrl+Alt+G)
- Use only built-in nodes

**Future Enhancement:**
Modify `material_conversion/converter.py` to handle node groups.

---

### Issue: Animated materials don't update

**Symptom:**
Keyframed material properties don't animate during render.

**Cause:** Hydra dirty bits not properly tracking animated properties.

**Status:** Known limitation, requires deeper integration.

---

## Debugging Workflow

### Step 1: Verify Installation
```bash
# Run verification script
blender --python tests/verify_installation.py
```

### Step 2: Enable Verbose Logging
```bash
# Launch Blender with debug output
BLENDER_USER_SCRIPTS=~/.config/blender/4.1/scripts \
MOONRAY_PROFILE=1 \
blender --debug-all
```

### Step 3: Test Minimal Scene
```python
# Create absolute minimal test
import bpy

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Add sphere
bpy.ops.mesh.primitive_uv_sphere_add()

# Add simple material
mat = bpy.data.materials.new("TestMat")
mat.use_nodes = True
bpy.context.active_object.data.materials.append(mat)

# Add light
bpy.ops.object.light_add(type='SUN')

# Try rendering
bpy.context.scene.render.engine = 'MOONRAY_HYDRA'
```

### Step 4: Check Logs Systematically
1. System Console (Window → Toggle System Console)
2. Info Editor (change editor type to Info)
3. Terminal output if launched from command line

---

## Getting Further Help

If none of these solutions work:

1. **Gather information:**
   - Blender version: Help → About Blender
   - USD version: `from pxr import Usd; print(Usd.GetVersion())`
   - OS and distribution
   - Complete error messages from console

2. **Create minimal reproduction:**
   - Save a .blend file with the issue
   - List exact steps to reproduce
   - Include screenshots if relevant

3. **Check resources:**
   - MoonRay issues: https://github.com/dreamworksanimation/openmoonray/issues
   - USD issues: https://github.com/PixarAnimationStudios/USD/issues
   - Blender USD: https://devtalk.blender.org

4. **File a detailed bug report:**
   - Include all gathered information
   - Attach minimal .blend file if possible
   - Describe expected vs actual behavior
