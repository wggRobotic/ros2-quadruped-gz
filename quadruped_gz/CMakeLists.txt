cmake_minimum_required(VERSION 3.10)
project(quadruped_gz)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(trajectory_msgs REQUIRED)
find_package(quadruped_leg_controller REQUIRED)
find_package(controller_manager REQUIRED)
find_package(hardware_interface REQUIRED)

# Add executables
add_executable(simple_joint_pos_controller src/simple_joint_pos_controller.cpp)

# Link dependencies
ament_target_dependencies(simple_joint_pos_controller
  rclcpp
  sensor_msgs
  trajectory_msgs
  quadruped_leg_controller
  controller_manager
  hardware_interface
)

# Install executables
install(TARGETS simple_joint_pos_controller
  RUNTIME DESTINATION lib/${PROJECT_NAME}
)

# Install directories
install(
  DIRECTORY urdf launch config worlds
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()