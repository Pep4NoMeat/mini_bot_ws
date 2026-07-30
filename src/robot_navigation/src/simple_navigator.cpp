#include "robot_navigation/simple_navigator.hpp"

SimpleNavigator::SimpleNavigator() : Node("simple_navigator")
{

    // this->declare_parameter("goal_x", 7.0);
    // this->declare_parameter("goal_y", 8.0);

    // this->get_parameter("goal_x", goal_x_);
    // this->get_parameter("goal_y", goal_y_);

    goal_x_ = 0.0;
    goal_y_ = 0.0;

    cmd_pub_ = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);

    goal_sub_ = this->create_subscription<geometry_msgs::msg::PoseStamped>("/goal_pose", 10, std::bind(&SimpleNavigator::goal_callback, this, std::placeholders::_1));

    odom_sub_ = this->create_subscription<nav_msgs::msg::Odometry>(
        "/odom", 10, std::bind(&SimpleNavigator::odom_callback, this, std::placeholders::_1));

    timer_ = this->create_wall_timer(
        std::chrono::milliseconds(100),
        std::bind(
            &SimpleNavigator::control_callback,
            this));
}

void SimpleNavigator::odom_callback(
    const nav_msgs::msg::Odometry::SharedPtr msg)
{

    robot_x_ =
        msg->pose.pose.position.x;

    robot_y_ =
        msg->pose.pose.position.y;

    auto q =
        msg->pose.pose.orientation;

    tf2::Quaternion quat(
        q.x,
        q.y,
        q.z,
        q.w);

    double roll;
    double pitch;

    tf2::Matrix3x3(quat)
        .getRPY(
            roll,
            pitch,
            robot_yaw_);

    odom_ready_ = true;

    RCLCPP_INFO_THROTTLE(
        this->get_logger(),
        *this->get_clock(),
        500,
        "robot x %.2f y %.2f yaw %.2f",
        robot_x_,
        robot_y_,
        robot_yaw_);
}

void SimpleNavigator::control_callback()
{
    if (!odom_ready_)
    {
        return;
    }

    if(!goal_received_)
    {
        return;
    }

    auto msg =
        geometry_msgs::msg::Twist();

    double dx =
        goal_x_ - robot_x_;

    double dy =
        goal_y_ - robot_y_;

    double distance =
        sqrt(
            dx * dx +
            dy * dy);

    double target_yaw = atan2(dy, dx);

    // double yaw_error = target_yaw - robot_yaw_;
    double yaw_error = normalize_angle(target_yaw - robot_yaw_);

    // if (std::abs(yaw_error) > 0.2)
    // {
    //     msg.angular.z = 0.5 * yaw_error;
    // }
    // else
    // {
    //     msg.linear.x = 0.2;
    // }
    double kp = 1.0;

    msg.linear.x = 0.2;

    msg.angular.z = kp * yaw_error;


    msg.angular.z =
        std::clamp(
            msg.angular.z,
            -0.5,
            0.5
        );

    if (distance < 0.1)
    {
        RCLCPP_INFO(
            this->get_logger(),
            "Goal reached!");

        cmd_pub_->publish(
            geometry_msgs::msg::Twist());

        return;
    }

    cmd_pub_->publish(msg);

    RCLCPP_INFO_THROTTLE(
        this->get_logger(),
        *this->get_clock(),
        500,
        "distance %.2f target %.2f yaw %.2f error %.2f",
        distance,
        target_yaw,
        robot_yaw_,
        yaw_error);
}

void SimpleNavigator::goal_callback(const geometry_msgs::msg::PoseStamped::SharedPtr msg)
{
    goal_x_ = msg->pose.position.x;
    goal_y_ = msg->pose.position.y;

    goal_received_ = true;

    RCLCPP_INFO(
        this->get_logger(),
        "new goal x %.2f y %.2f",
        goal_x_,
        goal_y_
    );
}

double SimpleNavigator::normalize_angle(double angle)
{
    while(angle > M_PI)
    {
        angle -= 2*M_PI;
    }

    while(angle < -M_PI)
    {
        angle += 2*M_PI;
    }

    return angle;
}