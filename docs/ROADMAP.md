# MoonRay Blender Integration - Implementation Roadmap

## Phase Breakdown

This roadmap breaks down the integration into manageable phases with clear success criteria.

---

## Phase 0: Prerequisites & Environment Setup (Week 1)

**Estimated Time:** 1-2 days

### Goals
- [ ] Verify system meets requirements
- [ ] Install all build dependencies
- [ ] Set up development environment
- [ ] Familiarize with USD and Hydra concepts

### Tasks

#### Linux (Ubuntu/Debian):
```bash
sudo apt-get update && sudo apt-get install -y \
    build-essential cmake git \
    libboost-all-dev libtbb-dev \
    libopenexr-dev libopenvdb-dev \
    libopensubdiv-dev libglfw3-dev \
    python3-dev python3-pip ispc
```

#### macOS:
```bash
brew install cmake boost tbb \
    openexr openvdb opensubdiv \
    ispc qt@5 glfw
```

### Success Criteria
- ✓ All dependencies installed
- ✓ `cmake --version` shows 3.23+
- ✓ `python3 --version` shows 3.10+
- ✓ `ispc --version` shows 1.18+

---

## Phase 1: Build USD (Week 1)

**Estimated Time:** 2-4 hours (mostly compilation)

### Goals
- [ ] Build USD matching Blender's version
- [ ] Verify USD installation
- [ ] Understand USD basics

### Tasks

```bash
cd ~/moonray_build
git clone https://github.com/PixarAnimationStudios/USD.git
cd USD
git checkout v23.11

python3 build_scripts/build_usd.py \
    --no-imaging \
    --no-examples \
    --no-tutorials \
    ~/usd-23.11
```

### Success Criteria
- ✓ `~/usd-23.11/bin/usdview --version` works
- ✓ Can view a USD file: `usdview ~/usd-23.11/extras/usd/tutorials/simpleShading/sphere.usda`
- ✓ Python can import USD: `python3 -c "from pxr import Usd; print(Usd.GetVersion())"`

### Troubleshooting
- Build fails → Check build_usd.log in USD directory
- Missing dependencies → Re-run dependency installation
- Python errors → Ensure Python 3.10+ is default

---

## Phase 2: Build MoonRay (Week 1-2)

**Estimated Time:** 1-3 hours (compilation)

### Goals
- [ ] Build MoonRay from source
- [ ] Verify MoonRay can render
- [ ] Understand RDL2 scene description

### Tasks

```bash
cd ~/moonray_build
git clone --recurse-submodules \
    https://github.com/dreamworksanimation/openmoonray.git
cd openmoonray

mkdir build && cd build
cmake .. \
    -DCMAKE_INSTALL_PREFIX=~/moonray \
    -DCMAKE_PREFIX_PATH=~/usd-23.11

cmake --build . --parallel $(nproc)
cmake --install .
```

### Success Criteria
- ✓ `~/moonray/bin/moonray --version` works
- ✓ Can render test scene: `cd ~/moonray && bin/moonray testdata/rectangle.rdl`
- ✓ RDL2 libraries present: `ls ~/moonray/rdl2dso/`

### Troubleshooting
- TBB errors → Install libtbb-dev or specify TBB_ROOT_DIR
- OpenVDB errors → May need to build OpenVDB 9.0+ from source
- Linker errors → Check all dependencies are installed

---

## Phase 3: Build hdMoonRay Delegate (Week 2)

**Estimated Time:** 30-60 minutes

### Goals
- [ ] Build hdMoonRay plugin
- [ ] Verify plugin loads in USD environment
- [ ] Understand Hydra delegate architecture

### Tasks

```bash
cd ~/moonray_build
git clone https://github.com/dreamworksanimation/hdMoonRay.git
cd hdMoonRay

mkdir build && cd build
cmake .. \
    -DUSD_ROOT=~/usd-23.11 \
    -DMOONRAY_ROOT=~/moonray \
    -DCMAKE_INSTALL_PREFIX=~/hdmoonray

cmake --build . --parallel $(nproc)
cmake --install .
```

### Success Criteria
- ✓ Plugin file exists: `find ~/hdmoonray -name "hdMoonRay.so"`
- ✓ Plugin loads: `export PXR_PLUGINPATH_NAME=~/hdmoonray/plugin/usd && usdrecord --renderer HdMoonRayRendererPlugin test.usda`

### Troubleshooting
- CMake can't find MoonRay → Set MOONRAY_ROOT env var
- CMake can't find USD → Set USD_ROOT env var
- Build errors → Check USD version matches (23.11)

---

## Phase 4: Install Blender Add-on (Week 2)

**Estimated Time:** 15-30 minutes

### Goals
- [ ] Install add-on in Blender
- [ ] Configure paths correctly
- [ ] Verify basic registration

### Tasks

```bash
# Copy add-on
cp -r moonray-blender-integration/addon \
      ~/.config/blender/4.1/scripts/addons/moonray_renderer

# Start Blender
blender
```

In Blender:
1. Edit → Preferences → Add-ons
2. Search "MoonRay"
3. Enable checkbox
4. Configure paths:
   - MoonRay Root: `~/moonray`
   - Plugin Path: `~/hdmoonray/plugin/usd/hdMoonRay.so`
5. Save Preferences

### Success Criteria
- ✓ Add-on appears in preferences
- ✓ Both checkmarks are green (✓ MoonRay root found, ✓ delegate found)
- ✓ No errors in System Console
- ✓ MoonRay appears in Render Engine dropdown

### Troubleshooting
- Add-on not found → Check installation path
- Red checkmarks → Verify paths are absolute and correct
- Import errors → Check Python version matches Blender's Python

---

## Phase 5: Test Basic Rendering (Week 2-3)

**Estimated Time:** 1-2 hours

### Goals
- [ ] Render simple scene in viewport
- [ ] Verify material conversion works
- [ ] Complete first successful render

### Tasks

1. **Create test scene:**
   ```python
   import bpy
   
   # Clear scene
   bpy.ops.object.select_all(action='SELECT')
   bpy.ops.object.delete()
   
   # Add objects
   bpy.ops.mesh.primitive_monkey_add()
   bpy.ops.object.light_add(type='AREA', location=(5, -5, 5))
   bpy.ops.object.camera_add(location=(7, -7, 5))
   
   # Set camera
   bpy.context.scene.camera = bpy.context.active_object
   ```

2. **Configure render:**
   - Render Properties → Engine → MoonRay (Hydra)
   - Sampling → 64 samples
   - Max Depth → 8

3. **Test viewport:**
   - Switch to Rendered shading mode
   - Wait for progressive refinement

4. **Test final render:**
   - Press F12
   - Wait for completion

### Success Criteria
- ✓ Viewport renders progressively
- ✓ Objects are visible with lighting
- ✓ F12 produces final render
- ✓ No crashes or errors

### Troubleshooting
- Black viewport → Check lights exist, camera set
- Crashes → See ABI compatibility in COMMON_ISSUES.md
- Slow rendering → Reduce samples to 32

---

## Phase 6: Material System Testing (Week 3)

**Estimated Time:** 2-4 hours

### Goals
- [ ] Test all Principled BSDF parameters
- [ ] Verify texture mapping works
- [ ] Test material updates

### Tasks

1. **Test constant values:**
   - Base Color variation
   - Metallic 0.0, 0.5, 1.0
   - Roughness 0.0, 0.5, 1.0
   - IOR variations

2. **Test textures:**
   - Base Color map
   - Roughness map
   - Metallic map
   - Normal map

3. **Test live updates:**
   - Change material while viewport rendering
   - Verify changes appear within seconds

### Success Criteria
- ✓ All Principled BSDF parameters affect render
- ✓ Textures load and display correctly
- ✓ Material changes update in real-time
- ✓ Export to JSON shows correct conversion

### Troubleshooting
- Materials all white/black → Debug with material export to JSON
- Textures not loading → Ensure absolute paths
- Slow updates → Reduce viewport samples

---

## Phase 7: Advanced Features (Week 4+)

**Estimated Time:** Ongoing

### Goals
- [ ] Implement custom shaders (DwaHair, DwaFabric)
- [ ] Add render pass support
- [ ] Enable Arras distributed rendering
- [ ] Optimize performance

### Optional Enhancements

#### Custom Shaders
- Extend material converter for DwaHair
- Create Blender node groups as proxies
- Test with hair/fur objects

#### Render Passes
- Normal pass
- Depth pass
- Cryptomatte
- Ambient occlusion

#### Arras Integration
- Set up Arras coordinator
- Configure render nodes
- Test distributed rendering

#### Performance
- Shader cache optimization
- Texture streaming
- Adaptive sampling tuning

---

## Validation Checkpoints

### Checkpoint 1: Environment Ready
- [ ] All dependencies installed
- [ ] USD builds successfully
- [ ] Can run `usdview`

**If blocked:** Review Phase 0-1 troubleshooting

### Checkpoint 2: MoonRay Working
- [ ] MoonRay builds successfully
- [ ] Can render test scenes
- [ ] RDL2 system understood

**If blocked:** Check MoonRay GitHub issues, review build logs

### Checkpoint 3: Delegate Built
- [ ] hdMoonRay builds
- [ ] Plugin loads in USD
- [ ] No library dependency errors

**If blocked:** Verify USD version match, check library paths

### Checkpoint 4: Blender Integration
- [ ] Add-on installs
- [ ] Paths configured
- [ ] MoonRay appears in render engines

**If blocked:** Review add-on installation, check Blender version

### Checkpoint 5: Basic Rendering
- [ ] Viewport renders
- [ ] F12 renders
- [ ] Materials convert

**If blocked:** See COMMON_ISSUES.md, test minimal scenes

---

## Time Estimates Summary

| Phase | Minimum | Typical | Maximum |
|-------|---------|---------|---------|
| 0: Prerequisites | 1 hour | 2 hours | 4 hours |
| 1: USD Build | 2 hours | 3 hours | 6 hours |
| 2: MoonRay Build | 1 hour | 2 hours | 4 hours |
| 3: hdMoonRay Build | 30 min | 1 hour | 2 hours |
| 4: Add-on Install | 15 min | 30 min | 1 hour |
| 5: Basic Testing | 1 hour | 2 hours | 4 hours |
| 6: Material Testing | 2 hours | 3 hours | 6 hours |
| **Total (Phases 0-6)** | **8 hours** | **14 hours** | **27 hours** |

**Realistic Timeline:** 2-3 days for experienced developers, 1 week for those new to USD/Hydra.

---

## Success Metrics

### Minimum Viable Integration
- [ ] Renders simple geometry (cube, sphere, monkey)
- [ ] Basic materials work (solid colors)
- [ ] Viewport updates
- [ ] F12 final render works

### Production-Ready Integration
- [ ] Complex materials (textures, normal maps)
- [ ] Multiple lights
- [ ] Large scenes (100+ objects)
- [ ] Stable over extended use
- [ ] Performance acceptable (<10s for HD frame)

### Advanced Integration
- [ ] Custom shaders (DwaHair, etc.)
- [ ] Render passes
- [ ] Distributed rendering
- [ ] Production pipeline integration

---

## Risk Mitigation

### High Risk Areas

1. **ABI Compatibility**
   - **Risk:** Blender crashes due to USD version mismatch
   - **Mitigation:** Build against exact USD version
   - **Fallback:** Use Blender's bundled USD if possible

2. **Material Conversion**
   - **Risk:** Complex node trees fail to convert
   - **Mitigation:** Start with Principled BSDF only
   - **Fallback:** UsdPreviewSurface fallback system

3. **Performance**
   - **Risk:** Rendering too slow for practical use
   - **Mitigation:** Adaptive sampling, viewport optimization
   - **Fallback:** Reduce quality settings for interactive work

### Contingency Plans

**If Phase 2 (MoonRay) fails:**
- Use pre-built MoonRay binaries if available
- Test with simpler render delegate first (hdStorm)
- Consider containerized build environment

**If Phase 5 (Basic Rendering) fails:**
- Test with AMD Hydra add-on to verify Blender's Hydra works
- Simplify to absolute minimum scene
- Check for library conflicts with `ldd`

---

## Next Steps After Completion

1. **Create production assets:**
   - Build material library
   - Create render presets
   - Develop pipeline tools

2. **Optimize workflow:**
   - Benchmark vs other renderers
   - Profile bottlenecks
   - Tune settings for production

3. **Contribute back:**
   - Share improvements
   - Write tutorials
   - Report bugs to respective projects

4. **Scale up:**
   - Set up render farm
   - Integrate with pipeline
   - Train team members
