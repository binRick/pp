#!/bin/bash
# Apple Silicon. Preserve existing builds because libretro nightlies can change.
set -eu
cd "$(dirname "$0")"
mkdir -p build
core=mame2003_plus_libretro.dylib
if [ ! -f "build/$core" ]; then
    dir=$(mktemp -d)
    trap 'rm -rf "$dir"' EXIT
    curl -fLSs "https://buildbot.libretro.com/nightly/apple/osx/arm64/latest/$core.zip" -o "$dir/core.zip"
    unzip -q "$dir/core.zip" "$core" -d "$dir"
    mv "$dir/$core" build/
fi
shasum -a 256 "build/$core"
