#!/usr/bin/env bash
# Start the D2 and RViz together, or subscribe to an existing driver.
set -eo pipefail
cd "$(dirname "$(realpath "$0")")"
if [[ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]]; then
  echo "请在图形桌面中运行 RViz2。" >&2
  exit 1
fi
source /opt/ros/humble/setup.bash
if ! command -v rviz2 >/dev/null; then
  echo "请先安装 RViz2：sudo apt install ros-humble-rviz2" >&2
  exit 1
fi
if [[ "${1:-}" == --viewer-only ]]; then
  exec rviz2 -d "$PWD/src/orbbec_d2_camera/config/d2.rviz"
fi
if [[ ! -f install/orbbec_d2_camera/share/orbbec_d2_camera/config/d2.rviz ]]; then
  ./build.sh
fi
exec ./start.sh preview:=false enable_rgb:=true enable_ir:=true rviz:=true "$@"
