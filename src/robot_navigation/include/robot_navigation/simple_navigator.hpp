#include "rclcpp/rclcpp.hpp"
#include <memory>
#include "geometry_msgs/msg/twist.hpp"
#include "geometry_msgs/msg/pose_stamped.hpp"
#include "sensor_msgs/msg/laser_scan.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "tf2/LinearMath/Quaternion.hpp"
#include "tf2/LinearMath/Matrix3x3.h"
#include <chrono>
#include <algorithm>

class SimpleNavigator : public rclcpp::Node{
public:
    SimpleNavigator();

private:
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_pub_;

    rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr odom_sub_;

    rclcpp::Subscription<geometry_msgs::msg::PoseStamped>::SharedPtr goal_sub_;

    rclcpp::Subscription<sensor_msgs::msg::LaserScan>::SharedPtr scan_sub_;

    rclcpp::TimerBase::SharedPtr timer_;

    sensor_msgs::msg::LaserScan::SharedPtr latest_scan_;

    double robot_x_;
    double robot_y_;
    double robot_yaw_;

    double goal_x_;
    double goal_y_;
    double target_yaw_;

    bool odom_ready_ = false;
    bool goal_received_ = false;
    bool scan_ready_ = false;

    void odom_callback(const nav_msgs::msg::Odometry::SharedPtr msg);
    
    void control_callback();

    void goal_callback(const geometry_msgs::msg::PoseStamped::SharedPtr msg);

    void scan_callback(const sensor_msgs::msg::LaserScan::SharedPtr msg);

    double normalize_angle(double angle);

    float get_front_distance(sensor_msgs::msg::LaserScan::SharedPtr scan);
};
