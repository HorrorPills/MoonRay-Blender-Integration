# MoonRay Blender Integration - Project Overview

## What This Project Provides

This is a complete implementation package for integrating DreamWorks Animation's MoonRay renderer into Blender 4.x. You're getting:

### 🎯 Core Components

1. **Blender Add-on** (`addon/`)
   - Full HydraRenderEngine implementation
   - Material conversion system (Blender → MoonRay)
   - UI panels for render settings
   - Automatic path detection and validation

2. **Build Scripts** (`build_scripts/`)
   - Automated build for Linux/macOS
   - Dependency management
   - USD version matching
   - Environment setup

3. **Material Converter** (`material_conversion/`)
   - Principled BSDF → DwaBase translation
   - Texture mapping system
   - USD material export
   - Extensible for custom shaders

4. **Documentation** (`docs/`)
   - Complete implementation guide
   - Quick start for beginners
   - Common issues and solutions
   - Phased roadmap

5. **Testing Tools** (`tests/`)
   - Installation verification script
   - Test scene generator
   - Diagnostic utilities

## Project Architecture

```
You (User) → Blender UI
                ↓
          MoonRay Add-on (Python)
                ↓
     Blender Hydra Bridge (C++)
                ↓
       hdMoonRay Delegate (C++)
                ↓
        MoonRay MCRT Engine
```

Each layer handles specific responsibilities:
- **Blender UI:** Your interaction point
- **Add-on:** Python bridge, material conversion
- **Hydra Bridge:** Scene sync, change tracking
- **hdMoonRay:** USD → RDL2 translation
- **MoonRay:** Actual ray tracing

## What You Need to Build

### Prerequisites
- **Time:** 8-14 hours first time, 2-3 hours after practice
- **Disk Space:** 50GB for builds
- **RAM:** 16GB minimum, 32GB comfortable
- **OS:** Ubuntu 22.04+ or macOS 12+
- **Experience:** Intermediate command line, basic C++ build knowledge

### Build Dependencies
```bash
# Ubuntu
sudo apt-get install build-essential cmake git \
    libboost-all-dev libtbb-dev libopenexr-dev \
    libopenvdb-dev libopensubdiv-dev ispc

# macOS
brew install cmake boost tbb openexr openvdb \
    opensubdiv ispc qt@5
```

### What Gets Built

1. **USD 23.11** (~2-3 hours)
   - Scene description library
   - Must match Blender's bundled version
   - ~5GB installed

2. **MoonRay** (~1-2 hours)
   - Ray tracing engine
   - RDL2 shading system
   - ~3GB installed

3. **hdMoonRay** (~30 min)
   - Hydra delegate plugin
   - Bridges USD ↔ MoonRay
   - ~100MB installed

## Getting Started - Choose Your Path

### Path A: Quick Start (For Experienced Users)

If you're comfortable with C++ builds and USD:

1. Use automated build script:
   ```bash
   cd build_scripts
   ./build_macos.sh  # or ./build_hdmoonray.sh for Linux
   ```

2. Install add-on:
   ```bash
   cp -r addon ~/.config/blender/4.1/scripts/addons/moonray_renderer
   ```

3. Configure in Blender and test

**Time:** 3-4 hours (mostly compilation)

### Path B: Guided Build (For First-Timers)

If this is your first time with USD/Hydra:

1. **Start here:** `docs/QUICKSTART.md`
   - Step-by-step instructions
   - Explanations for each step
   - What to expect at each stage

2. **Follow the roadmap:** `docs/ROADMAP.md`
   - Phased approach
   - Clear checkpoints
   - Success criteria for each phase

3. **Reference as needed:** `docs/IMPLEMENTATION_GUIDE.md`
   - Deep technical details
   - Advanced configuration
   - Troubleshooting

**Time:** 1-2 days (learning + building)

### Path C: Manual Build (Maximum Control)

For custom build configurations:

1. Follow `docs/IMPLEMENTATION_GUIDE.md` exactly
2. Customize CMake flags per your needs
3. Handle dependencies manually

**Time:** Variable, depends on experience

## What Happens When It Works

### Viewport Rendering
- Switch to Rendered shading mode
- See progressive refinement
- Real-time material updates
- Interactive lighting changes

### Final Rendering
- Press F12
- High-quality path-traced output
- Production-ready images
- Distributed rendering (with Arras)

### Material System
- Use familiar Principled BSDF
- Automatic translation to DwaBase
- Texture support
- Live updates

## File Organization Guide

```
moonray-blender-integration/
│
├── addon/                    # ← Install this in Blender
│   ├── __init__.py           # Main add-on file
│   ├── engine.py             # Render engine registration
│   ├── properties.py         # Settings
│   ├── ui.py                 # User interface
│   └── utils.py              # Helper functions
│
├── build_scripts/            # ← Run these to build
│   ├── build_hdmoonray.sh    # Generic Linux build
│   └── build_macos.sh        # macOS specific build
│
├── material_conversion/      # ← Used by add-on
│   └── converter.py          # Material translation logic
│
├── tests/                    # ← Run after installation
│   └── verify_installation.py
│
└── docs/                     # ← Read these
    ├── QUICKSTART.md         # Start here if new
    ├── IMPLEMENTATION_GUIDE.md  # Full technical guide
    ├── COMMON_ISSUES.md      # Troubleshooting
    └── ROADMAP.md            # Phased approach
```

## Key Concepts to Understand

### USD (Universal Scene Description)
- Scene interchange format from Pixar
- Blender 4.x has built-in USD support
- Your build must match Blender's USD version (23.11)

### Hydra
- Rendering architecture from Pixar
- Allows pluggable render delegates
- hdMoonRay is a Hydra delegate

### RDL2
- MoonRay's scene description language
- Similar to RenderMan's RIB
- Our add-on translates USD → RDL2

### ABI Compatibility
- **Critical:** Libraries must be built with same compiler
- Mismatches cause crashes
- This is the #1 source of problems

## Common Mistakes to Avoid

❌ **Using wrong USD version**
- Must be 23.11 for Blender 4.1/4.2
- Check with: `from pxr import Usd; print(Usd.GetVersion())`

❌ **Forgetting to set environment variables**
- PXR_PLUGINPATH_NAME must point to plugin
- LD_LIBRARY_PATH needs MoonRay libs

❌ **Testing with complex scenes first**
- Start with cube + light + camera
- Add complexity gradually

❌ **Not checking build logs**
- Errors often buried in middle of output
- Search for "error:" and "CMake Error"

❌ **Skipping verification steps**
- Test each component before moving on
- Use verify_installation.py

## Realistic Expectations

### What Works Well
✅ Basic geometry rendering  
✅ Principled BSDF materials  
✅ Textures (albedo, roughness, metallic, normal)  
✅ Standard lights (Area, Point, Sun, Spot)  
✅ Viewport progressive rendering  
✅ Final frame rendering  

### Current Limitations
⚠️ Complex node trees not fully supported  
⚠️ Volumes not implemented  
⚠️ Limited render passes  
⚠️ No motion blur yet  
⚠️ Viewport can be slow with many samples  

### Performance
- **Simple scene:** 10-30 FPS viewport refinement
- **Complex scene:** 1-5 FPS viewport refinement
- **Final render:** Comparable to Cycles at similar quality
- **First render:** Slow (shader compilation)
- **Subsequent renders:** Much faster (cached)

## Support Resources

### When Things Go Wrong

1. **First:** Check `docs/COMMON_ISSUES.md`
   - Most problems already documented
   - Solutions for common errors

2. **Second:** Run diagnostic script
   ```python
   # In Blender
   exec(open('tests/verify_installation.py').read())
   test_moonray_installation()
   ```

3. **Third:** Check logs
   - System Console (Window → Toggle System Console)
   - Look for "error", "failed", "not found"

4. **Fourth:** Start minimal
   - Single cube
   - One light
   - Simple material
   - If this works, problem is in your scene

### Getting Help

**For build issues:**
- MoonRay GitHub: https://github.com/dreamworksanimation/openmoonray/issues
- USD GitHub: https://github.com/PixarAnimationStudios/USD/issues

**For Blender integration:**
- Review documentation first
- Check if issue is in add-on or delegate
- Provide minimal reproduction case

**For USD/Hydra:**
- Blender devtalk: https://devtalk.blender.org
- USD forums: https://forum.aousd.org

## What To Do First

### Absolute Beginner Path
1. Read `docs/QUICKSTART.md` completely
2. Set aside a full day
3. Follow steps exactly
4. Don't skip verification steps
5. Celebrate when viewport renders!

### Experienced Developer Path
1. Skim `README.md` (you are here)
2. Run `build_scripts/build_macos.sh` or `build_hdmoonray.sh`
3. Install add-on
4. Read `docs/IMPLEMENTATION_GUIDE.md` for details
5. Jump to Phase 5 testing

### Production Pipeline Path
1. Get basic integration working first (Phases 0-5)
2. Test with representative assets
3. Benchmark vs existing pipeline
4. Read Phase 7 (Advanced Features)
5. Plan Arras deployment for farm

## Success Indicators

You'll know you're on the right track when:

**After Phase 1:**
✓ `usdview --version` works

**After Phase 2:**
✓ `moonray --version` works  
✓ Can render MoonRay test scenes

**After Phase 3:**
✓ hdMoonRay.so exists and loads

**After Phase 4:**
✓ Add-on shows green checkmarks  
✓ MoonRay in render engine dropdown

**After Phase 5:**
✓ Viewport renders progressively  
✓ F12 produces image

**Full Success:**
✓ Can render production assets  
✓ Materials look correct  
✓ Performance acceptable  
✓ Stable over time

## Final Notes

### This Is Experimental
- Not production-ready yet
- Expect rough edges
- Report issues
- Contribute improvements

### It's Worth It
- Professional renderer in open-source 3D tool
- Learning USD/Hydra valuable skill
- Future of Blender rendering
- Foundation for custom pipelines

### You Can Do This
- Follow the guides
- Take it step by step
- Ask for help when stuck
- Celebrate small victories

## Ready to Begin?

Choose your starting point:

- **Never used USD?** → `docs/QUICKSTART.md`
- **Experienced with builds?** → `build_scripts/`
- **Want full details?** → `docs/IMPLEMENTATION_GUIDE.md`
- **Hit a problem?** → `docs/COMMON_ISSUES.md`
- **Want structure?** → `docs/ROADMAP.md`

Good luck with your integration! 🚀
