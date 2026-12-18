#!/usr/bin/env bash
set -eo pipefail

root=$(cd "$(dirname "$0")" && pwd)
ap=${ARDUPILOT_HOME:-"$root/3rdparty/ardupilot"}
ap=$(realpath -m "$ap")
mkdir -p "$root/sitl"
cd "$root/sitl"

if [[ -x "$ap/Tools/autotest/sim_vehicle.py" ]]; then
    exec "$ap/Tools/autotest/sim_vehicle.py" -v Rover --model JSON \
        --add-param-file="$root/wildthumper.parm" --out 127.0.0.1:14551 "$@"
fi

# Вариант без сборки ArduPilot из исходников.
if [[ ! -x ../3rdparty/ardurover || ! -f ../3rdparty/rover.parm ]] || ! command -v mavproxy.py >/dev/null; then
    echo "Нужны ArduRover и MAVProxy. См. установку в README.md." >&2
    exit 1
fi

../3rdparty/ardurover -S --model JSON --defaults ../3rdparty/rover.parm,../wildthumper.parm &
rover_pid=$!
stop_rover() {
    kill "$rover_pid" 2>/dev/null || true
    wait "$rover_pid" 2>/dev/null || true
}
trap stop_rover EXIT

mavproxy.py --master=tcp:127.0.0.1:5760 --sitl=127.0.0.1:5501 \
    --out=127.0.0.1:14550 --out=127.0.0.1:14551 "$@"
