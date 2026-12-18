cmake_minimum_required(VERSION 3.8)
project(mobile_manipulator)

find_package(ament_cmake REQUIRED)

install(DIRECTORY urdf worlds launch config DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/arm_demo.py DESTINATION lib/${PROJECT_NAME} RENAME arm_demo)

ament_package()
