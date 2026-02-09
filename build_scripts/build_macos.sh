#!/bin/bash
# macOS specific build script for MoonRay and hdMoonRay
# Handles Homebrew dependencies and macOS-specific paths

set -e

echo "=================================================="
echo "MoonRay + hdMoonRay Build Script for macOS"
echo "=================================================="

# Detect architecture
ARCH=$(uname -m)
echo "Architecture: $ARCH"

# Homebrew prefix differs by architecture
if [ "$ARCH" = "arm64" ]; then
    BREW_PREFIX="/opt/homebrew"
else
    BREW_PREFIX="/usr/local"
fi

echo "Homebrew prefix: $BREW_PREFIX"

# Check dependencies
echo ""
echo "Checking dependencies..."

REQUIRED_DEPS=(
    "cmake"
    "boost"
    "tbb"
    "opensubdiv"
    "openvdb"
    "ispc"
    "qt@5"
)

MISSING_DEPS=()

for dep in "${REQUIRED_DEPS[@]}"; do
    if ! brew list "$dep" &>/dev/null; then
        MISSING_DEPS+=("$dep")
    fi
done

if [ ${#MISSING_DEPS[@]} -ne 0 ]; then
    echo "Missing dependencies: ${MISSING_DEPS[*]}"
    read -p "Install missing dependencies? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        brew install "${MISSING_DEPS[@]}"
    else
        echo "Cannot proceed without dependencies"
        exit 1
    fi
fi

# Configuration
WORKSPACE="${HOME}/moonray_workspace"
mkdir -p "$WORKSPACE"

MOONRAY_SRC="$WORKSPACE/openmoonray"
USD_SRC="$WORKSPACE/USD"
HDMOONRAY_SRC="$WORKSPACE/hdMoonRay"

INSTALL_PREFIX="$WORKSPACE/install"
USD_INSTALL="$INSTALL_PREFIX/USD"
MOONRAY_INSTALL="$INSTALL_PREFIX/openmoonray"

# Blender's USD version
USD_VERSION="v23.11"

echo ""
echo "Workspace: $WORKSPACE"
echo "Install prefix: $INSTALL_PREFIX"
echo ""

# Step 1: Build USD
echo "=================================================="
echo "Step 1: Building USD $USD_VERSION"
echo "=================================================="

if [ ! -d "$USD_SRC" ]; then
    echo "Cloning USD..."
    cd "$WORKSPACE"
    git clone https://github.com/PixarAnimationStudios/USD.git
    cd USD
    git checkout "$USD_VERSION"
else
    echo "USD source already exists"
fi

cd "$USD_SRC"

# USD build with macOS flags
python3 build_scripts/build_usd.py \
    --no-imaging \
    --no-examples \
    --no-tutorials \
    --no-docs \
    --build-variant release \
    --build-args="-DCMAKE_CXX_STANDARD=17" \
    "$USD_INSTALL"

if [ $? -ne 0 ]; then
    echo "ERROR: USD build failed"
    exit 1
fi

# Step 2: Build MoonRay
echo ""
echo "=================================================="
echo "Step 2: Building MoonRay"
echo "=================================================="

if [ ! -d "$MOONRAY_SRC" ]; then
    echo "Cloning MoonRay..."
    cd "$WORKSPACE"
    git clone --recurse-submodules https://github.com/dreamworksanimation/openmoonray.git
else
    echo "MoonRay source already exists"
fi

cd "$MOONRAY_SRC"

# Create build directory
BUILD_DIR="$MOONRAY_SRC/build"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

# Configure MoonRay with USD
cmake .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$MOONRAY_INSTALL" \
    -DCMAKE_PREFIX_PATH="$USD_INSTALL;$BREW_PREFIX" \
    -DPYTHON_EXECUTABLE=$(which python3) \
    -DBoost_ROOT="$BREW_PREFIX" \
    -DTBB_ROOT_DIR="$BREW_PREFIX" \
    -DOPENEXR_ROOT="$BREW_PREFIX" \
    -DOPENSUBDIV_ROOT="$BREW_PREFIX" \
    -DOPENVDB_ROOT="$BREW_PREFIX" \
    -DISPC_EXECUTABLE="$BREW_PREFIX/bin/ispc"

# Build
cmake --build . --config Release --parallel $(sysctl -n hw.ncpu)

# Install
cmake --install .

# Step 3: Build hdMoonRay
echo ""
echo "=================================================="
echo "Step 3: Building hdMoonRay"
echo "=================================================="

if [ ! -d "$HDMOONRAY_SRC" ]; then
    echo "Cloning hdMoonRay..."
    cd "$WORKSPACE"
    git clone https://github.com/dreamworksanimation/hdMoonRay.git
else
    echo "hdMoonRay source already exists"
fi

cd "$HDMOONRAY_SRC"

BUILD_DIR="$HDMOONRAY_SRC/build"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

cmake .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$INSTALL_PREFIX/hdMoonRay" \
    -DCMAKE_PREFIX_PATH="$USD_INSTALL;$MOONRAY_INSTALL;$BREW_PREFIX" \
    -DUSD_ROOT="$USD_INSTALL" \
    -DMOONRAY_ROOT="$MOONRAY_INSTALL" \
    -DPYTHON_EXECUTABLE=$(which python3)

cmake --build . --config Release --parallel $(sysctl -n hw.ncpu)
cmake --install .

# Find plugin
PLUGIN_PATH=$(find "$INSTALL_PREFIX/hdMoonRay" -name "hdMoonRay.dylib" | head -n 1)

echo ""
echo "=================================================="
echo "Build Complete!"
echo "=================================================="
echo ""
echo "Installation Summary:"
echo "  USD:        $USD_INSTALL"
echo "  MoonRay:    $MOONRAY_INSTALL"
echo "  hdMoonRay:  $INSTALL_PREFIX/hdMoonRay"
echo "  Plugin:     $PLUGIN_PATH"
echo ""
echo "Environment Setup:"
echo "  export MOONRAY_ROOT='$MOONRAY_INSTALL'"
echo "  export PXR_PLUGINPATH_NAME='$(dirname "$PLUGIN_PATH")'"
echo "  export DYLD_LIBRARY_PATH='$MOONRAY_INSTALL/lib:$USD_INSTALL/lib:\$DYLD_LIBRARY_PATH'"
echo ""
echo "To use in Blender:"
echo "  1. Install the MoonRay add-on"
echo "  2. Set MoonRay Installation Path to: $MOONRAY_INSTALL"
echo "  3. Set hdMoonRay Plugin Path to: $PLUGIN_PATH"
echo ""

# Create launch script for Blender
LAUNCH_SCRIPT="$INSTALL_PREFIX/launch_blender.sh"
cat > "$LAUNCH_SCRIPT" << 'EOF'
#!/bin/bash
# Launch Blender with MoonRay environment

export MOONRAY_ROOT="$MOONRAY_INSTALL"
export PXR_PLUGINPATH_NAME="$(dirname "$PLUGIN_PATH")"
export DYLD_LIBRARY_PATH="$MOONRAY_INSTALL/lib:$USD_INSTALL/lib:$DYLD_LIBRARY_PATH"

# Find Blender
BLENDER_APP="/Applications/Blender.app/Contents/MacOS/Blender"

if [ ! -f "$BLENDER_APP" ]; then
    echo "Blender not found at: $BLENDER_APP"
    echo "Please specify path to Blender executable:"
    read -r BLENDER_APP
fi

echo "Launching Blender with MoonRay environment..."
"$BLENDER_APP" "$@"
EOF

chmod +x "$LAUNCH_SCRIPT"
echo "Created Blender launch script: $LAUNCH_SCRIPT"
