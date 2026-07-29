#include "rclcpp/rclcpp.hpp"
#include <memory>
#include "geometry_msgs/msg/twist.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "tf2/LinearMath/Quaternion.hpp"
#include "tf2/LinearMath/Matrix3x3.h"
#include <chrono>

class SimpleNavigator : public rclcpp::Node{
public:
    SimpleNavigator();

private:
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_pub_;

    rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr odom_sub_;

    rclcpp::TimerBase::SharedPtr timer_;

    double robot_x_;
    double robot_y_;
    double robot_yaw_;

    double goal_x_;
    double goal_y_;
    double target_yaw_;

    bool odom_ready_ = false;


    void odom_callback(const nav_msgs::msg::Odometry::SharedPtr msg);
    
    void control_callback();
};
