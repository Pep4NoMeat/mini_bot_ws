cmake_minimum_required(VERSION 3.8)
project(robot_navigation)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(tf2 REQUIRED)
find_package(sensor_msgs REQUIRED)

find_package(nav2_core REQUIRED)
find_package(pluginlib REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)
find_package(nav2_costmap_2d REQUIRED)
find_package(tf2_ros REQUIRED)


# uncomment the following section in order to fill in
# further dependencies manually.
# find_package(<dependency> REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

add_executable(
    simple_navigator
    src/simple_navigator.cpp
    src/main.cpp
)

target_include_directories(
    simple_navigator
    PUBLIC
    include
)

ament_target_dependencies(
    simple_navigator
    rclcpp
    nav_msgs
    geometry_msgs
    tf2
    sensor_msgs
)

install(
    TARGETS simple_navigator
    DESTINATION lib/${PROJECT_NAME}
)

# =========================
# Global Planner Plugin
# =========================

# 定义 Global Planner 插件库名称
set(planner_library_name ${PROJECT_NAME}_planner)
set(controller_library_name ${PROJECT_NAME}_controller)

# 创建 Global Planner 共享库
add_library(${planner_library_name} SHARED
  src/nav2_custom_planner.cpp
)

# 创建 Global Controller 共享库
add_library(${controller_library_name} SHARED
  src/nav2_custom_controller.cpp
)

target_include_directories(
  ${planner_library_name}
  PUBLIC
  include
)

target_include_directories(
  ${controller_library_name}
  PUBLIC
  include
)

# 指定 Global Planner的依赖
ament_target_dependencies(
  ${planner_library_name}
  nav2_core
  pluginlib
  rclcpp_lifecycle
  nav2_costmap_2d
  tf2_ros
  nav_msgs
  geometry_msgs
)

# 指定 Global Controller的依赖
ament_target_dependencies(
  ${controller_library_name}
  nav2_core
  pluginlib
  rclcpp_lifecycle
  nav2_costmap_2d
  tf2_ros
  nav_msgs
  geometry_msgs
)

# 安装 Global Planner 库
install(TARGETS ${planner_library_name}
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION lib/${PROJECT_NAME}
)

# 安装 Global Controller 库
install(TARGETS ${controller_library_name}
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION lib/${PROJECT_NAME}
)

# =========================
# 头文件
# =========================

# 安装头文件
install(DIRECTORY include/
  DESTINATION include/
)

# =========================
# Plugin Description
# =========================

# 导出 Nav2 插件描述文件
pluginlib_export_plugin_description_file(
  nav2_core
  custom_planner_plugin.xml
)

pluginlib_export_plugin_description_file(
  nav2_core
  custom_controller_plugin.xml
)

install(DIRECTORY
  config
  DESTINATION share/${PROJECT_NAME}/
)

ament_package()
