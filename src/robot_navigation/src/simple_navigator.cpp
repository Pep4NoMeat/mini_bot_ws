#include "robot_navigation/simple_navigator.hpp"

SimpleNavigator::SimpleNavigator() : Node("simple_navigator")
{

    // this->declare_parameter("goal_x", 7.0);
    // this->declare_parameter("goal_y", 8.0);

    // this->get_parameter("goal_x", goal_x_);
    // this->get_parameter("goal_y", goal_y_);

    cmd_pub_ = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);

    goal_sub_ = this->create_subscription<geometry_msgs::msg::PoseStamped>("/goal_pose", 10, std::bind(&SimpleNavigator::goal_callback, this, std::placeholders::_1));

    odom_sub_ = this->create_subscription<nav_msgs::msg::Odometry>(
        "/odom", 10, std::bind(&SimpleNavigator::odom_callback, this, std::placeholders::_1));

    scan_sub_ = this->create_subscription<sensor_msgs::msg::LaserScan>("/scan", 10, std::bind(&SimpleNavigator::scan_callback, this, std::placeholders::_1));

    timer_ = this->create_wall_timer(
        std::chrono::milliseconds(100),
        std::bind(
            &SimpleNavigator::control_callback,
            this));
}

void SimpleNavigator::odom_callback(const nav_msgs::msg::Odometry::SharedPtr msg)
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
    if(!odom_ready_ || !goal_received_ || !scan_ready_)
    {
        return;
    }

    double front_distance = get_front_distance(latest_scan_);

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

    // msg.linear.x = 0.2;

    // msg.angular.z = kp * yaw_error;

    
    if (distance < 0.1)
    {
        RCLCPP_INFO(
            this->get_logger(),
            "Goal reached!");

        cmd_pub_->publish(
            geometry_msgs::msg::Twist());

        return;
    }

    if(front_distance < 0.5)
    {
        //避障
        msg.linear.x = 0;
        msg.angular.z = 0.5;
    }
    else
    {
        //正常导航
        msg.linear.x = 0.2;
        msg.angular.z = kp*yaw_error;
    }

    msg.angular.z =
        std::clamp(
            msg.angular.z,
            -0.5,
            0.5
        );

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

void SimpleNavigator::scan_callback(sensor_msgs::msg::LaserScan::SharedPtr msg)
{
    latest_scan_ = msg;
    scan_ready_ = true;

}

//角度归一化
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

float SimpleNavigator::get_front_distance(sensor_msgs::msg::LaserScan::SharedPtr scan)
{
    
    float min_distance = scan->range_max;

    for(size_t i=0; i<scan->ranges.size(); i++)
    {

        float angle =
            scan->angle_min +
            i * scan->angle_increment;


        if(angle > -0.52 && angle < 0.52)
        {

            float range = scan->ranges[i];


            if(std::isfinite(range))
            {
                if(range < min_distance)
                {
                    min_distance = range;
                }
            }

        }

    }


    return min_distance;
}