from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.actions import Node
from launch.substitutions import Command
import os 
from ament_index_python.packages import get_package_share_path
from launch.actions import DeclareLaunchArgument


def generate_launch_description():

    urdf_path = os.path.join(get_package_share_path("bumperbot_description"),
                             "urdf", "bumperbot.urdf.xacro")
    rviz_config_path = os.path.join(get_package_share_path("my_robot_description"),
                                    "rviz", "robot_config.rviz")
    
    model_arg = DeclareLaunchArgument(
        name="model",
        default_value=urdf_path
    )
    
    robot_description = ParameterValue(Command(["xacro ", urdf_path]), value_type=str)

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description}]
    )

    joint_state_publisher_gui = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui" 
    )
    
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
    )

    return LaunchDescription([
        model_arg,
        robot_state_publisher,
        joint_state_publisher_gui,
        rviz,
    ])