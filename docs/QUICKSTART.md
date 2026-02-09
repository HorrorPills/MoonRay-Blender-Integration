# MoonRay for Blender - Quick Start Guide

## TL;DR - For Experienced Users

```bash
# 1. Build USD 23.11
git clone https://github.com/PixarAnimationStudios/USD.git && cd USD
git checkout v23.11
python3 build_scripts/build_usd.py ~/usd-23.11

# 2. Build MoonRay
git clone --recurse-submodules https://github.com/dreamworksanimation/openmoonray.git
cd openmoonray && mkdir build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=~/moonray -DCMAKE_PREFIX_PATH=~/usd-23.11
cmake --build . --parallel && cmake --install .

# 3. Build hdMoonRay
git clone https://github.com/dreamworksanimation/hdMoonRay.git
cd hdMoonRay && mkdir build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=~/hdmoonray \
         -DUSD_ROOT=~/usd-23.11 \
         -DMOONRAY_ROOT=~/moonray
cmake --build . --parallel && cmake --install .

# 4. Install Blender add-on
cp -r addon ~/.config/blender/4.1/scripts/addons/moonray_renderer

# 5. Configure in Blender
# Edit → Preferences → Add-ons → MoonRay Renderer
# Set paths:
#   MoonRay Root: ~/moonray
#   Plugin Path: ~/hdmoonray/plugin/usd/hdMoonRay.so
```

## For First-Time Users

### What You're Building

You're integrating a professional production renderer (MoonRay) into Blender. This involves:
1. Building USD (the scene description library)
2. Building MoonRay (the renderer)
3. Building hdMoonRay (the bridge between USD and MoonRay)
4. Installing a Blender add-on to connect everything

### Time Requirements

- **Experience Level:** Intermediate to advanced
- **Build Time:** 2-4 hours (mostly compilation)
- **Setup Time:** 30 minutes
- **Total:** Half a day for complete setup

### Prerequisites Checklist

Before starting, ensure you have:

- [ ] **Operating System:** Ubuntu 22.04+ or macOS 12+
- [ ] **Storage:** 50GB free space
- [ ] **RAM:** 16GB minimum (32GB for comfortable builds)
- [ ] **Blender:** Version 4.1 or newer
- [ ] **Command Line:** Comfortable with terminal commands
- [ ] **Development Tools:** Installed (see below)

### Step-by-Step Build Process

#### On Ubuntu:

```bash
# Install build dependencies
sudo apt-get update
sudo apt-get install -y \
    build-essential \
    cmake \
    git \
    python3-dev \
    libboost-all-dev \
    libtbb-dev \
    libopenexr-dev \
    libopenvdb-dev \
    libopensubdiv-dev \
    libglfw3-dev \
    libx11-dev \
    ispc

# Create workspace
mkdir -p ~/moonray_build && cd ~/moonray_build
```

#### On macOS:

```bash
# Install Homebrew if not present
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install cmake boost tbb openexr openvdb opensubdiv ispc qt@5

# Create workspace
mkdir -p ~/moonray_build && cd ~/moonray_build
```

#### Build USD (Both Platforms):

```bash
cd ~/moonray_build

# Clone USD
git clone https://github.com/PixarAnimationStudios/USD.git
cd USD

# IMPORTANT: Check out version matching Blender
# For Blender 4.1/4.2, use v23.11
git checkout v23.11

# Build (this takes 30-60 minutes)
python3 build_scripts/build_usd.py \
    --no-imaging \
    --no-examples \
    --no-tutorials \
    ~/usd-23.11

# Verify
~/usd-23.11/bin/usdview --version
```

Expected output: Something like `Usd version 23.11`

#### Build MoonRay:

```bash
cd ~/moonray_build

# Clone with submodules
git clone --recurse-submodules https://github.com/dreamworksanimation/openmoonray.git
cd openmoonray

# Create build directory
mkdir build && cd build

# Configure
export USD_ROOT=~/usd-23.11
cmake .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=~/moonray \
    -DCMAKE_PREFIX_PATH=$USD_ROOT \
    -DPYTHON_EXECUTABLE=$(which python3)

# Build (this takes 30-60 minutes)
cmake --build . --config Release --parallel $(nproc 2>/dev/null || sysctl -n hw.ncpu)

# Install
cmake --install .

# Verify
~/moonray/bin/moonray --version
```

#### Build hdMoonRay:

```bash
cd ~/moonray_build

# Clone
git clone https://github.com/dreamworksanimation/hdMoonRay.git
cd hdMoonRay

# Build
mkdir build && cd build

cmake .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=~/hdmoonray \
    -DCMAKE_PREFIX_PATH="$USD_ROOT;$HOME/moonray" \
    -DUSD_ROOT=$USD_ROOT \
    -DMOONRAY_ROOT=$HOME/moonray

cmake --build . --config Release --parallel $(nproc 2>/dev/null || sysctl -n hw.ncpu)
cmake --install .

# Verify plugin exists
find ~/hdmoonray -name "hdMoonRay.so" -o -name "hdMoonRay.dylib"
```

You should see a path like: `~/hdmoonray/plugin/usd/hdMoonRay.so`

#### Install Blender Add-on:

**Linux:**
```bash
# Copy add-on to Blender's scripts directory
cp -r /path/to/moonray-blender-integration/addon \
      ~/.config/blender/4.1/scripts/addons/moonray_renderer
```

**macOS:**
```bash
# Copy add-on
cp -r /path/to/moonray-blender-integration/addon \
      ~/Library/Application\ Support/Blender/4.1/scripts/addons/moonray_renderer
```

**Or use Blender's UI:**
1. In Blender: Edit → Preferences → Add-ons
2. Click "Install..." button
3. Navigate to `addon` folder and select it
4. Click "Install Add-on"

#### Configure in Blender:

1. Launch Blender
2. Go to **Edit → Preferences → Add-ons**
3. Search for "MoonRay"
4. Check the box to enable it
5. Expand the add-on settings (click the arrow)
6. Configure paths:
   - **MoonRay Installation Path:** `/home/youruser/moonray` (or full path)
   - **hdMoonRay Plugin Path:** `/home/youruser/hdmoonray/plugin/usd/hdMoonRay.so`
7. Verify green checkmarks appear
8. Click "Save Preferences"

### Testing Your Installation

#### Test 1: Run Verification Script

1. In Blender, open the **Scripting** workspace (top menu bar)
2. Click "New" to create a new text block
3. Paste the contents of `tests/verify_installation.py`
4. Click "Run Script"
5. Check the console (Window → Toggle System Console) for results

Expected output: All tests should pass with ✓ marks.

#### Test 2: Simple Render

1. Delete the default cube (X → Delete)
2. Add a monkey: Add → Mesh → Monkey
3. Add a light: Add → Light → Area
4. Position light above and to the side
5. Go to **Render Properties** panel (camera icon on right)
6. Change **Render Engine** to "MoonRay (Hydra)"
7. In top-right viewport corner, click the sphere icon for shading
8. Select **Rendered** shading mode

**What should happen:**
- Viewport should start rendering progressively
- You should see the monkey with basic lighting
- Image should refine over a few seconds

**If it doesn't work:**
- Check System Console for error messages
- Verify all paths in add-on preferences
- See Troubleshooting section below

#### Test 3: Material Update

1. With monkey selected, go to **Material Properties** (sphere icon)
2. You should see a material already assigned
3. Find the **Principled BSDF** node settings
4. Change **Base Color** to bright red
5. Change **Metallic** to 0.8
6. Change **Roughness** to 0.2

**What should happen:**
- Material should update in viewport within 1-2 seconds
- Monkey should look red and metallic

### Troubleshooting

#### "hdMoonRay plugin not found"

**Symptom:** Error message in console about plugin not loading

**Solutions:**
1. Double-check the plugin path in preferences
2. Verify file exists: `ls ~/hdmoonray/plugin/usd/hdMoonRay.so`
3. Check permissions: `ls -l ~/hdmoonray/plugin/usd/hdMoonRay.so`
4. Set environment variable before launching Blender:
   ```bash
   export PXR_PLUGINPATH_NAME=~/hdmoonray/plugin/usd
   blender &
   ```

#### Blender crashes immediately

**Symptom:** Blender crashes when switching to MoonRay engine

**Cause:** Usually ABI incompatibility between Blender's USD and your build

**Solutions:**
1. Verify USD versions match:
   ```python
   # In Blender Python console
   from pxr import Usd
   print(Usd.GetVersion())
   ```
2. Check GCC/Clang version used for builds matches
3. Rebuild everything with same compiler
4. Consider using same build flags as Blender itself

#### Black viewport

**Symptom:** Viewport switches to rendered mode but stays black

**Causes & Solutions:**
1. **No lights in scene** → Add a light
2. **Camera not configured** → Add camera with Add → Camera
3. **Delegate not loading** → Check console for errors
4. **Material issues** → Try deleting all materials and re-adding

#### Slow performance

**Symptom:** Viewport renders very slowly

**Solutions:**
1. Reduce samples: Render Properties → MoonRay → Sampling → 32 samples
2. Reduce max depth: Max Depth → 4
3. Enable adaptive sampling
4. Reduce viewport resolution
5. Use simpler materials initially

### Next Steps

Once basic rendering works:

1. **Read the full guide:** `docs/IMPLEMENTATION_GUIDE.md`
2. **Experiment with materials:** Try different Principled BSDF settings
3. **Test with textures:** Add image textures to materials
4. **Optimize settings:** Find balance between quality and speed
5. **Explore advanced features:** Arras, custom shaders, render passes

### Getting Help

**For build issues:**
- Check official MoonRay docs: https://docs.openmoonray.org
- MoonRay GitHub issues: https://github.com/dreamworksanimation/openmoonray/issues

**For Blender integration:**
- Review `docs/IMPLEMENTATION_GUIDE.md`
- Check console logs carefully
- Start with minimal scenes

**For USD/Hydra:**
- Blender USD docs: https://projects.blender.org/blender/blender/wiki/USD-Hydra-Design
- USD docs: https://openusd.org/release/index.html

### Success Indicators

You'll know everything is working when:

- ✓ Viewport renders progressively when in Rendered mode
- ✓ Material changes update in real-time
- ✓ F12 renders produce final images
- ✓ No error messages in console
- ✓ Render completes in reasonable time

### Performance Expectations

**Viewport (Interactive):**
- Simple scene: 10-30 FPS refinement
- Medium scene: 2-10 FPS refinement
- Complex scene: <1 FPS but progressive

**Final Render:**
- Quality depends on sample count
- 128 samples: Good for tests
- 512+ samples: Production quality
- Adaptive sampling helps significantly

Congratulations! You now have a professional production renderer integrated into Blender.
