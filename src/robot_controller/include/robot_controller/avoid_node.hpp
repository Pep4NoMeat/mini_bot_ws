#ifndef ROBOT_CONTROLLER__AVOID_NODE_HPP_
#define ROBOT_CONTROLLER__AVOID_NODE_HPP_


#include "rclcpp/rclcpp.hpp"

#include "geometry_msgs/msg/twist.hpp"

#include "sensor_msgs/msg/laser_scan.hpp"


class AvoidNode : public rclcpp::Node
{

public:

    AvoidNode();


private:

    void timer_callback();


    void scan_callback(
        sensor_msgs::msg::LaserScan::SharedPtr msg
    );


    float get_front_distance(
        sensor_msgs::msg::LaserScan::SharedPtr scan
    );


private:

    double linear_speed_;

    double obstacle_distance_;


    rclcpp::Publisher<
        geometry_msgs::msg::Twist
    >::SharedPtr cmd_pub_;


    rclcpp::Subscription<
        sensor_msgs::msg::LaserScan
    >::SharedPtr scan_sub_;


    rclcpp::TimerBase::SharedPtr timer_;


    sensor_msgs::msg::LaserScan::SharedPtr latest_scan_;


    bool scan_ready_ = false;

};


#endif