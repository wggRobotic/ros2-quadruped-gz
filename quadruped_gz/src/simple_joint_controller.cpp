#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/joint_state.hpp"
#include "trajectory_msgs/msg/joint_trajectory.hpp"
#include <vector>
#include <string>
#include <memory>
#include <cmath>

class SimpleJointController : public rclcpp::Node {
public:
    SimpleJointController() : Node("simple_joint_controller") {
        // Joint names in der korrekten Reihenfolge (wie in deiner XACRO)
        joint_names_ = {
            "FL", "FL_leg", "FL_foot", 
            "FR", "FR_leg", "FR_foot",
            "BL", "BL_leg", "BL_foot",
            "BR", "BR_leg", "BR_foot",
        };
        
        // Subscriber für Trajectory Input
        trajectory_input_sub_ = this->create_subscription<trajectory_msgs::msg::JointTrajectory>(
            "/joint_commands", 10,
            std::bind(&SimpleJointController::trajectoryCallback, this, std::placeholders::_1));
        
        // Publisher für Trajectory Output (mit Joint Names)
        trajectory_output_pub_ = this->create_publisher<trajectory_msgs::msg::JointTrajectory>(
            "/joint_trajectory_controller/joint_trajectory", 10);
        
        RCLCPP_INFO(this->get_logger(), "Simple Joint Controller gestartet mit %zu Joints", joint_names_.size());
    }

private:
    void trajectoryCallback(const trajectory_msgs::msg::JointTrajectory::SharedPtr msg) {
        RCLCPP_INFO(this->get_logger(), "Trajectory empfangen");
        
        // Sicherheitsprüfung
        if (msg->points.empty()) {
            RCLCPP_WARN(this->get_logger(), "Leere Trajectory Nachricht");
            return;
        }
        
        // Erstelle Output-Trajectory mit Joint Names
        auto output_trajectory = std::make_shared<trajectory_msgs::msg::JointTrajectory>();
        
        
        // Joint Names anfügen
        output_trajectory->joint_names = joint_names_;
        
        // Kopiere Trajectory Points
        output_trajectory->points = msg->points;

        output_trajectory->points[0].time_from_start.sec = 0;
        output_trajectory->points[0].time_from_start.nanosec = 100;
        
        // Publish auf Output Topic
        trajectory_output_pub_->publish(*output_trajectory);
        
        RCLCPP_INFO(this->get_logger(), "Trajectory mit %zu Joint Names weitergeleitet", joint_names_.size());
    }
    
    // Member Variablen
    rclcpp::Subscription<trajectory_msgs::msg::JointTrajectory>::SharedPtr trajectory_input_sub_;
    rclcpp::Publisher<trajectory_msgs::msg::JointTrajectory>::SharedPtr trajectory_output_pub_;
    
    std::vector<std::string> joint_names_;
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    
    try {
        auto node = std::make_shared<SimpleJointController>();
        rclcpp::spin(node);
    } catch (const std::exception& e) {
        std::cerr << "Exception: " << e.what() << std::endl;
        return 1;
    }
    
    rclcpp::shutdown();
    return 0;
}