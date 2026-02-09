#!/bin/bash
# Build script for hdMoonRay with Blender-compatible USD version
# Run this after building MoonRay itself

set -e  # Exit on error

# Configuration
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Default paths - customize these for your system
MOONRAY_ROOT="${MOONRAY_ROOT:-/opt/openmoonray}"
USD_ROOT="${USD_ROOT:-/usr/local/USD}"
BUILD_DIR="${BUILD_DIR:-$PROJECT_ROOT/build}"
INSTALL_PREFIX="${INSTALL_PREFIX:-$PROJECT_ROOT/install}"

# Blender's USD version - CRITICAL: Must match!
# For Blender 4.1/4.2, this is typically USD 23.11
USD_VERSION="23.11"

# Number of parallel jobs
JOBS=$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)

echo "=================================================="
echo "hdMoonRay Build Configuration"
echo "=================================================="
echo "MoonRay Root:     $MOONRAY_ROOT"
echo "USD Root:         $USD_ROOT"
echo "Build Directory:  $BUILD_DIR"
echo "Install Prefix:   $INSTALL_PREFIX"
echo "Target USD:       $USD_VERSION"
echo "Parallel Jobs:    $JOBS"
echo "=================================================="

# Verify MoonRay is installed
if [ ! -d "$MOONRAY_ROOT" ]; then
    echo "ERROR: MoonRay root not found: $MOONRAY_ROOT"
    echo "Please build MoonRay first or set MOONRAY_ROOT environment variable"
    exit 1
fi

# Verify USD is installed
if [ ! -d "$USD_ROOT" ]; then
    echo "ERROR: USD root not found: $USD_ROOT"
    echo "Please install USD or set USD_ROOT environment variable"
    exit 1
fi

# Check USD version compatibility
echo ""
echo "Checking USD version compatibility..."
USD_INSTALLED_VERSION=$(pkg-config --modversion usd 2>/dev/null || echo "unknown")
echo "Installed USD version: $USD_INSTALLED_VERSION"
echo "Required USD version:  $USD_VERSION (for Blender compatibility)"

if [ "$USD_INSTALLED_VERSION" != "$USD_VERSION" ]; then
    echo "WARNING: USD version mismatch detected!"
    echo "This may cause ABI incompatibilities with Blender"
    echo ""
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Clone hdMoonRay if not present
HDMOONRAY_SRC="$PROJECT_ROOT/hdMoonRay"
if [ ! -d "$HDMOONRAY_SRC" ]; then
    echo ""
    echo "Cloning hdMoonRay repository..."
    git clone https://github.com/dreamworksanimation/hdMoonRay.git "$HDMOONRAY_SRC"
fi

# Create build directory
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

# CMake configuration
echo ""
echo "Configuring CMake..."

cmake "$HDMOONRAY_SRC" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$INSTALL_PREFIX" \
    -DCMAKE_PREFIX_PATH="$USD_ROOT;$MOONRAY_ROOT" \
    -DUSD_ROOT="$USD_ROOT" \
    -DMOONRAY_ROOT="$MOONRAY_ROOT" \
    -DPXR_BUILD_TESTS=OFF \
    -DPXR_BUILD_EXAMPLES=OFF \
    -DPXR_BUILD_TUTORIALS=OFF \
    -DPXR_BUILD_USD_IMAGING=ON \
    -DPXR_BUILD_USDVIEW=OFF \
    -DPXR_ENABLE_PYTHON_SUPPORT=ON \
    -DPYTHON_EXECUTABLE=$(which python3) \
    -DTBB_ROOT_DIR="$MOONRAY_ROOT" \
    -DBoost_ROOT="$MOONRAY_ROOT"

if [ $? -ne 0 ]; then
    echo "ERROR: CMake configuration failed"
    exit 1
fi

# Build
echo ""
echo "Building hdMoonRay..."
cmake --build . --config Release --parallel $JOBS

if [ $? -ne 0 ]; then
    echo "ERROR: Build failed"
    exit 1
fi

# Install
echo ""
echo "Installing hdMoonRay..."
cmake --install .

if [ $? -ne 0 ]; then
    echo "ERROR: Installation failed"
    exit 1
fi

# Find the installed plugin
PLUGIN_PATH=$(find "$INSTALL_PREFIX" -name "hdMoonRay.so" -o -name "libhdMoonRay.so" -o -name "hdMoonRay.dylib" | head -n 1)

if [ -z "$PLUGIN_PATH" ]; then
    echo "ERROR: hdMoonRay plugin not found after installation"
    exit 1
fi

echo ""
echo "=================================================="
echo "Build completed successfully!"
echo "=================================================="
echo "Plugin location: $PLUGIN_PATH"
echo ""
echo "Next steps:"
echo "1. Open Blender preferences"
echo "2. Go to Add-ons > MoonRay Renderer"
echo "3. Set 'hdMoonRay Plugin Path' to:"
echo "   $PLUGIN_PATH"
echo "4. Set 'MoonRay Installation Path' to:"
echo "   $MOONRAY_ROOT"
echo ""
echo "To test in Blender:"
echo "  - Set render engine to 'MoonRay' or 'MoonRay (Hydra)'"
echo "  - Create a simple scene with a cube"
echo "  - Check the console for any errors"
echo "=================================================="

# Create environment setup script
ENV_SCRIPT="$INSTALL_PREFIX/setup_env.sh"
cat > "$ENV_SCRIPT" << EOF
#!/bin/bash
# Environment setup for MoonRay Hydra delegate

export MOONRAY_ROOT="$MOONRAY_ROOT"
export PXR_PLUGINPATH_NAME="$(dirname "$PLUGIN_PATH")"
export LD_LIBRARY_PATH="$MOONRAY_ROOT/lib:\$LD_LIBRARY_PATH"
export DYLD_LIBRARY_PATH="$MOONRAY_ROOT/lib:\$DYLD_LIBRARY_PATH"

echo "MoonRay environment configured"
echo "Plugin path: \$PXR_PLUGINPATH_NAME"
EOF

chmod +x "$ENV_SCRIPT"
echo "Environment setup script created: $ENV_SCRIPT"
echo "Source this before running Blender: source $ENV_SCRIPT"
