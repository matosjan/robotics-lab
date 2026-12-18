# Манипулятор на Wild Thumper

[Видео заезда](docs/demo.mp4) · [Измерения](docs/demo.csv)

На шасси Wild Thumper я закрепил уменьшенную модель манипулятора по схеме Puma 560. Колёсами управляет ArduPilot SITL через MAVProxy, шестью осями руки — ROS 2. За основу взял [учебный ros2_ws](https://github.com/asmaslov/ros2_ws/tree/1272d3ba9aa9325b5fa7db937400a5adbce5dc6e).

## Сборка и запуск

На Ubuntu 22.04 [установите ROS 2 Humble, Gazebo Harmonic и остальные зависимости](docs/setup.md). Затем соберите и запустите проект из корня репозитория.

```bash
source /opt/ros/humble/setup.bash
colcon build
./start.sh sitl:=true
```

Откроются Gazebo, RViz2 и консоль MAVProxy в xterm. Для раздельного запуска выполните `./start.sh`, затем `./sitl-start.sh` во втором терминале.

## Демонстрация

Дождитесь `EKF3 IMU0 origin set` в MAVProxy и включите приводы.

```text
mode manual
rc 1 1500
rc 3 1500
arm throttle
```

После `ARMED` введите `rc 3 1650`. Пока платформа едет, запустите движение руки в другом терминале из корня проекта.

```bash
source install/setup.bash
ros2 run mobile_manipulator arm_demo
```

Для поворота введите в MAVProxy `rc 1 1590`, через секунду верните `rc 1 1500`. Для остановки выполните `rc 3 1500`, затем `disarm`.

В записанном заезде платформа прошла 2,46 м. Рука выполнила шесть поз с проверкой по `/joint_states`. Минимальный зазор между инструментом и площадкой составил около 10 см.

Тесты модели запускаются командой `colcon test && colcon test-result --verbose`.
