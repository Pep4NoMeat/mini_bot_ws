#include "robot_navigation/simple_navigator.hpp"

int main(int argc, char** argv)
{
    rclcpp::init(argc, argv);

    auto node = std::make_shared<SimpleNavigator>();
    
    rclcpp::spin(node);

    rclcpp::shutdown();
    
    return 0;
}
