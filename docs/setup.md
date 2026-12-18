# Установка на Ubuntu 22.04 x86-64

Подключите репозитории [ROS 2 Humble](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html) и [Gazebo Harmonic](https://gazebosim.org/docs/harmonic/install_ubuntu/). Пакеты моста для Harmonic конфликтуют с версиями для Fortress. Проверьте список изменений в apt.

```bash
git clone https://github.com/matosjan/robotics-lab.git
cd robotics-lab
sudo apt update
sudo apt install ros-humble-ros-base ros-humble-rviz2 ros-humble-xacro \
  ros-humble-robot-state-publisher ros-humble-ament-cmake-pytest \
  ros-humble-ros-gzharmonic-bridge ros-humble-ros-gzharmonic-sim \
  gz-harmonic python3-colcon-common-extensions python3-pip xterm \
  git curl cmake g++ pkg-config libgz-sim8-dev rapidjson-dev \
  libopencv-dev libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev
```

## Плагин ArduPilot для Gazebo

Выполните из корня проекта. Если плагин уже собран, достаточно указать в `ARDUPILOT_GAZEBO_BUILD` путь к каталогу с `libArduPilotPlugin.so`.

```bash
git clone https://github.com/ArduPilot/ardupilot_gazebo.git 3rdparty/ardupilot_gazebo
git -C 3rdparty/ardupilot_gazebo checkout f116b03552d05c8d0b0bed5ed67033a1183121d1
GZ_VERSION=harmonic cmake -S 3rdparty/ardupilot_gazebo \
  -B 3rdparty/ardupilot_gazebo/build -DCMAKE_BUILD_TYPE=Release
cmake --build 3rdparty/ardupilot_gazebo/build --target ArduPilotPlugin -j2
```

## MAVProxy и Rover SITL

```bash
python3 -m pip install --user MAVProxy==1.8.75 'numpy<2' opencv-python==4.11.0.86 future
export PATH="$HOME/.local/bin:$PATH"

curl -fL https://firmware.ardupilot.org/Rover/stable-4.6.3/sitl/ardurover -o 3rdparty/ardurover
curl -fL https://raw.githubusercontent.com/ArduPilot/ardupilot/Rover-4.6.3/Tools/autotest/default_params/rover.parm -o 3rdparty/rover.parm
echo '005a7b6a27c5bcf0e39af5fcaa1d6caecc903d9ce16a3caace7c78ea91dc788d  3rdparty/ardurover' | sha256sum -c - && chmod +x 3rdparty/ardurover
```

Если ArduPilot уже настроен, укажите в `ARDUPILOT_HOME` путь к его исходникам. При наличии исполняемого `Tools/autotest/sim_vehicle.py` скрипт выберет его, и скачивать Rover с параметрами не потребуется.

В новом терминале проверьте, что `mavproxy.py` доступен в `PATH`. Дальше переходите к [сборке и запуску](../README.md#сборка-и-запуск).
