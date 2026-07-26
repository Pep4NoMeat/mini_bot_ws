#include <memory>
#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "sensor_msgs/msg/laser_scan.hpp"
#include <functional>
#include <chrono>


class AvoidNode : public rclcpp::Node
{
public:
    //构造函数
    AvoidNode() : Node("avoid_node")
    {
        
        //创建命令发布者
        cmd_pub_ = this->create_publisher<geometry_msgs::msg::Twist>(
            "/cmd_vel",
            10
        );

        scan_sub_ = this->create_subscription<sensor_msgs::msg::LaserScan>(
            "/scan",
            10,
            std::bind(&AvoidNode::scan_callback, this, std::placeholders::_1)
        );

        timer_ = this->create_wall_timer(
            std::chrono::milliseconds(100),
            std::bind(&AvoidNode::timer_callback, this)
        );
        
        this->declare_parameter(
            "linear_speed",
            0.2
        );

        this->declare_parameter(
            "obstacle_distance",
            0.5
        );

        this->get_parameter(
            "linear_speed",
            linear_speed_
        );

        this->get_parameter(
            "obstacle_distance",
            obstacle_distance_
        );

    }

private:

    double linear_speed_;

    double obstacle_distance_;
    
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_pub_;

    rclcpp::Subscription<sensor_msgs::msg::LaserScan>::SharedPtr scan_sub_;

    rclcpp::TimerBase::SharedPtr timer_;

    sensor_msgs::msg::LaserScan::SharedPtr latest_scan_ ;

    bool scan_ready_ = false;

    void timer_callback(){

        if(!scan_ready_)
        {

            auto msg = geometry_msgs::msg::Twist();

            cmd_pub_->publish(msg);

            RCLCPP_WARN_THROTTLE(
                this->get_logger(),
                *this->get_clock(),
                5000,
                "waiting for laser..."
            );

            return;
        }

        auto msg = geometry_msgs::msg::Twist();


        float front_distance = get_front_distance(latest_scan_);

        if(front_distance < obstacle_distance_)
        {
            msg.linear.x = 0.0;
            msg.angular.z = 0.5;
        }
        else
        {
            msg.linear.x = linear_speed_;
        }

        RCLCPP_INFO(
            this->get_logger(),
            "front distance: %.2f",
            front_distance
        );

        cmd_pub_->publish(msg);

    }

    void scan_callback(sensor_msgs::msg::LaserScan::SharedPtr msg){
        latest_scan_  = msg;
        scan_ready_ = true;
    }

    float get_front_distance(sensor_msgs::msg::LaserScan::SharedPtr scan){

        float min_distance = 10.0;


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
    
};

int main(int argc, char **argv)
{
    //初始化
    rclcpp::init(argc, argv);

    //使用共享指针管理节点生命周期
    auto node = std::make_shared<AvoidNode>();

    //spin等待回调函数执行
    rclcpp::spin(node);

    //关闭
    rclcpp::shutdown();

    return 0;
}
