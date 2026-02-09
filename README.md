# MoonRay Hydra Delegate for Blender

![Status: Experimental](https://img.shields.io/badge/status-experimental-orange)
![Blender: 4.1+](https://img.shields.io/badge/blender-4.1%2B-blue)
![USD: 23.11](https://img.shields.io/badge/USD-23.11-green)

Integration of DreamWorks Animation's **MoonRay** production renderer into Blender 4.x via the USD Hydra delegate architecture.

## Overview

This project enables using MoonRay as a native render engine in Blender through:

- **hdMoonRay Delegate:** C++ plugin connecting USD Hydra to MoonRay's MCRT engine
- **Blender Add-on:** Python bridge registering MoonRay as a `HydraRenderEngine`
- **Material Converter:** Translation layer mapping Blender materials to MoonRay's RDL2 shaders
- **Arras Support:** Optional distributed rendering framework integration

### Why MoonRay in Blender?

**MoonRay** is DreamWorks Animation's open-source, physically-based renderer used for feature films. Benefits:

- ✅ **Production-proven:** Used in films like "How to Train Your Dragon: The Hidden World"
- ✅ **Modern PBRT:** Path tracing with advanced features (spectral rendering, deep compositing)
- ✅ **Distributed rendering:** Arras framework for render farms
- ✅ **Extensible:** Custom shaders via RDL2 scene description
- ✅ **Free & Open:** Apache 2.0 licensed

## Project Structure

```
moonray-blender-integration/
├── addon/                          # Blender add-on
│   ├── __init__.py                 # Add-on registration
│   ├── engine.py                   # HydraRenderEngine implementation
│   ├── properties.py               # Render settings
│   ├── ui.py                       # UI panels
│   └── utils.py                    # Helper functions
├── build_scripts/                  # Build automation
│   ├── build_hdmoonray.sh          # Linux/generic build script
│   └── build_macos.sh              # macOS-specific build
├── material_conversion/            # Shader translation
│   └── converter.py                # Blender → MoonRay material converter
├── tests/                          # Testing utilities
│   └── verify_installation.py     # Installation verification
└── docs/                           # Documentation
    ├── IMPLEMENTATION_GUIDE.md     # Comprehensive guide
    ├── QUICKSTART.md               # Quick start for new users
    └── COMMON_ISSUES.md            # Troubleshooting reference
```

## Quick Start

See [docs/QUICKSTART.md](docs/QUICKSTART.md) for detailed instructions.

### Prerequisites

- **OS:** Ubuntu 22.04+ or macOS 12+
- **Blender:** 4.1 or newer with USD Hydra support
- **Compiler:** GCC 11+ or Clang 14+
- **RAM:** 16GB minimum, 32GB recommended
- **Storage:** 50GB free for builds

### Installation Summary

```bash
# 1. Build USD matching Blender's version (23.11)
git clone https://github.com/PixarAnimationStudios/USD.git
cd USD && git checkout v23.11
python3 build_scripts/build_usd.py ~/usd-23.11

# 2. Build MoonRay
git clone --recurse-submodules https://github.com/dreamworksanimation/openmoonray.git
cd openmoonray && mkdir build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=~/moonray -DCMAKE_PREFIX_PATH=~/usd-23.11
cmake --build . && cmake --install .

# 3. Build hdMoonRay
git clone https://github.com/dreamworksanimation/hdMoonRay.git
cd hdMoonRay && mkdir build && cd build
cmake .. -DUSD_ROOT=~/usd-23.11 -DMOONRAY_ROOT=~/moonray
cmake --build . && cmake --install .

# 4. Install Blender add-on
cp -r addon ~/.config/blender/4.1/scripts/addons/moonray_renderer

# 5. Configure in Blender Preferences → Add-ons
```

## Features

### ✅ Currently Implemented

- [x] HydraRenderEngine registration
- [x] Viewport progressive rendering
- [x] Final frame rendering (F12)
- [x] Principled BSDF → DwaBase material conversion
- [x] Texture mapping (base color, roughness, metallic)
- [x] Normal map support
- [x] Basic light support (Area, Point, Sun, Spot)
- [x] Adaptive sampling
- [x] Render settings UI panels

### 🚧 In Progress / Planned

- [ ] Full material node tree traversal
- [ ] Custom shader support (DwaHair, DwaFabric, DwaLayered)
- [ ] Arras distributed rendering UI
- [ ] Render passes / AOVs (normals, depth, cryptomatte)
- [ ] Volume rendering support
- [ ] Motion blur
- [ ] Depth of field
- [ ] Alembic caching integration
- [ ] USD export with MoonRay materials

### Known Limitations

- **Cycles Nodes:** Only Principled BSDF is currently converted; other Cycles nodes are not yet supported
- **Volumetrics:** Volume rendering not implemented
- **Compositing:** Render passes limited to beauty pass currently
- **Performance:** First-time shader compilation can be slow
- **Platform:** Linux and macOS only (Windows not yet supported)

## Architecture

```
┌───────────────┐
│  Blender UI   │  User interacts with Blender interface
└───────┬───────┘
        │
        ▼
┌───────────────────────────────┐
│  MoonRay Add-on (Python)      │  Registers HydraRenderEngine
│  • engine.py                  │  Converts materials and scene data
│  • properties.py              │
│  • material_conversion/       │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│  Blender USD/Hydra (C++)      │  Blender's built-in Hydra support
│  • Dependency graph sync      │  Manages scene changes
│  • Render index updates       │  Tracks dirty bits
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│  hdMoonRay Delegate (C++)     │  Translates Hydra calls to MoonRay
│  • Scene descriptor           │  Creates RDL2 scene description
│  • Render buffer management   │  Manages image buffers
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│  MoonRay MCRT Engine (C++)    │  Performs actual rendering
│  • Path tracing               │  Monte Carlo ray tracing
│  • RDL2 shading system        │  Material evaluation
│  • Arras distributed (opt.)   │  Multi-machine rendering
└───────────────────────────────┘
```

## Material System

### Blender to MoonRay Shader Mapping

| Blender (Principled BSDF) | MoonRay (DwaBase)     | Type      |
|---------------------------|-----------------------|-----------|
| Base Color                | albedo                | Color/Tex |
| Metallic                  | metallic              | Float/Tex |
| Roughness                 | roughness             | Float/Tex |
| Specular                  | specular              | Float     |
| IOR                       | ior                   | Float     |
| Transmission              | transmission          | Float     |
| Emission                  | emission              | Color     |
| Clearcoat                 | clearcoat             | Float     |
| Normal                    | normal_map            | Texture   |

### Example Material Conversion

**Blender Material:**
```python
# Principled BSDF settings
Base Color: RGB(0.8, 0.2, 0.1)
Metallic: 0.7
Roughness: 0.3
IOR: 1.5
```

**Converted to MoonRay RDL2:**
```json
{
  "type": "DwaBase",
  "parameters": {
    "albedo": [0.8, 0.2, 0.1],
    "metallic": 0.7,
    "roughness": 0.3,
    "ior": 1.5
  }
}
```

## Development

### Building from Source

See [docs/IMPLEMENTATION_GUIDE.md](docs/IMPLEMENTATION_GUIDE.md) for detailed build instructions.

### Project Dependencies

**Runtime:**
- MoonRay (openmoonray)
- USD 23.11
- Blender 4.1+ with Hydra support

**Build Time:**
- CMake 3.23+
- C++17 compiler
- Python 3.10+
- Boost 1.70+
- TBB (Intel Threading Building Blocks)
- OpenEXR 3.1+
- OpenVDB 9.0+
- OpenSubdiv 3.5+
- ISPC 1.18+

### Testing

```bash
# Run installation verification in Blender
# File → Scripting → Open tests/verify_installation.py
# Click "Run Script"

# Or in Blender's Python console:
exec(open('/path/to/tests/verify_installation.py').read())
test_moonray_installation()
```

### Debugging

Enable debug logging:
```python
# In Blender's Python console or startup script
import logging
logging.basicConfig(level=logging.DEBUG)
```

Check MoonRay environment:
```bash
export MOONRAY_PROFILE=1
blender &
```

## Contributing

This is an experimental integration project. Contributions welcome:

1. **Bug Reports:** Open an issue with:
   - Blender version
   - USD version (from Blender's Python console: `from pxr import Usd; print(Usd.GetVersion())`)
   - MoonRay version
   - Console error messages
   - Minimal reproduction steps

2. **Pull Requests:**
   - Focus on material conversion improvements
   - Add support for additional Blender nodes
   - Improve error handling
   - Add render pass support

3. **Documentation:**
   - Tutorial videos
   - Production workflow examples
   - Shader library creation

## License

- **This project code:** Apache 2.0 License
- **MoonRay:** Apache 2.0 License
- **USD:** Modified Apache 2.0 License
- **Blender:** GNU GPL v3

## References

### MoonRay Resources
- **Official Site:** https://openmoonray.org
- **Documentation:** https://docs.openmoonray.org
- **GitHub:** https://github.com/dreamworksanimation/openmoonray
- **hdMoonRay:** https://github.com/dreamworksanimation/hdMoonRay

### USD/Hydra Resources
- **USD Home:** https://openusd.org
- **Hydra Overview:** https://graphics.pixar.com/usd/release/wp_usdhydra.html
- **Blender USD Design:** https://projects.blender.org/blender/blender/wiki/USD-Hydra-Design

### Related Projects
- **AMD HydraRenderEngine:** https://github.com/GPUOpen-LibrariesAndSDKs/BlenderUSDHydraAddon
- **Solaris (Houdini):** USD/Hydra integration reference

## Acknowledgments

- **DreamWorks Animation** for open-sourcing MoonRay
- **Pixar Animation Studios** for USD and Hydra
- **Blender Foundation** for Hydra integration in Blender 4.x
- **AMD** for reference Hydra add-on implementation

## Support

**For MoonRay-specific issues:**
- GitHub: https://github.com/dreamworksanimation/openmoonray/issues

**For Blender USD/Hydra:**
- Blender Chat: https://blender.chat (USD channel)
- Developer Forum: https://devtalk.blender.org

**For this integration:**
- See [docs/COMMON_ISSUES.md](docs/COMMON_ISSUES.md)
- Check existing issues before opening new ones

---

**Status:** This is an experimental research project. Not recommended for production use yet.

**Last Updated:** February 2026
