#!/usr/bin/env bash
set -eo pipefail

cd "$(dirname "$0")"
if [[ ! -f install/setup.bash ]]; then
    echo "Сначала выполните colcon build в корне проекта." >&2
    exit 1
fi
source install/setup.bash
plugin_dir=${ARDUPILOT_GAZEBO_BUILD:-"$PWD/3rdparty/ardupilot_gazebo/build"}
if [[ ! -f "$plugin_dir/libArduPilotPlugin.so" ]]; then
    echo "Не найден libArduPilotPlugin.so в $plugin_dir. Проверьте ARDUPILOT_GAZEBO_BUILD." >&2
    exit 1
fi
export GZ_SIM_SYSTEM_PLUGIN_PATH="$plugin_dir${GZ_SIM_SYSTEM_PLUGIN_PATH:+:$GZ_SIM_SYSTEM_PLUGIN_PATH}"
exec ros2 launch mobile_manipulator lab.launch.py "$@"
