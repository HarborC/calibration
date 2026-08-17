#!/usr/bin/env bash
set -euo pipefail

base_dir=$(cd "$(dirname "$0")" && pwd)
python_executable=${PYTHON_EXECUTABLE:-$(command -v python)}
python_prefix=$(
  "$python_executable" -c 'import sys; print(sys.prefix)'
)
python_include=$(
  "$python_executable" -c 'import sysconfig; print(sysconfig.get_path("include"))'
)
python_library=$(
  "$python_executable" -c 'import sysconfig; print(sysconfig.get_config_var("LDLIBRARY"))'
)
python_shared_library="$python_prefix/lib/$python_library"
if [[ ! -f "$python_shared_library" ]]; then
  python_shared_library=$(find "$python_prefix/lib" -maxdepth 1 -name 'libpython*.so' -type f | head -n 1)
fi

if [[ -z "$python_shared_library" || ! -f "$python_shared_library" ]]; then
  echo "Python shared library is unavailable under $python_prefix/lib" >&2
  exit 1
fi

cmake -S "$base_dir" -B "$base_dir/build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$base_dir/install" \
  -DPYTHON_EXECUTABLE="$python_executable" \
  -DPYTHON_INCLUDE_DIR="$python_include" \
  -DPYTHON_LIBRARY="$python_shared_library" \
  -DBLA_VENDOR=Generic
ninja -C "$base_dir/build"
ninja -C "$base_dir/build" install
