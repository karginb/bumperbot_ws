from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, AppendEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.actions import Node
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution, PythonExpression
import os
from os import pathsep
from ament_index_python.packages import get_package_share_path, get_package_share_directory
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from pathlib import Path


def generate_launch_description():

    urdf_path = os.path.join(get_package_share_path("bumperbot_description"),
                             "urdf", "bumperbot.urdf.xacro")
    rviz_config_path = os.path.join(get_package_share_path("bumperbot_description"),
                                    "rviz", "bumperbot.rviz")
    launch_path = os.path.join(get_package_share_path("ros_gz_sim"),
                                    "launch", "gz_sim.launch.py")
    
    bumperbot_description = get_package_share_directory("bumperbot_description")
    
    pkg_share_path = os.path.dirname(bumperbot_description)
    set_ign_resource_path = AppendEnvironmentVariable(
        name='IGN_GAZEBO_RESOURCE_PATH',
        value=pkg_share_path
    )
    
    ros_distro = os.environ["ROS_DISTRO"]
    is_ignition = "True" if ros_distro == "humble" else "False"
    
    model_arg = DeclareLaunchArgument(
        name="model",
        default_value=urdf_path
    )

    world_name_arg = DeclareLaunchArgument(
        name="world_name",
        default_value="empty"
    )

    world_path = PathJoinSubstitution([
        bumperbot_description,
        "worlds",
        PythonExpression(expression=["'", LaunchConfiguration("world_name"), "'", " + '.world'"])

    ])
    
    robot_description = ParameterValue(Command(["xacro ", LaunchConfiguration("model"),
                                                " is_ignition:=",
                                                is_ignition]), value_type=str)

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description}]
    )

    joint_state_publisher = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui"
    )
    
    model_path = str(Path(bumperbot_description).parent.resolve())
    model_path += pathsep + os.path.join(bumperbot_description, "models")

    gazebo_resource_path = SetEnvironmentVariable(
        "GZ_SIM_RESOURCE_PATH", model_path
    )

    gazebo = IncludeLaunchDescription(
                PythonLaunchDescriptionSource(launch_path),
                launch_arguments={
                    "gz_args": PythonExpression(["'", world_path, " -v 4 -r'"])
                }.items()
    )
    
    gz_spawn_entity = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=["-topic", "robot_description"]
    )
    
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=["-d", rviz_config_path]
    )

    gz_ros2_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "/clock@rosgraph_msgs/Clock[gz.msgs.Clock",
            "/imu@sensor_msgs/msg/Imu[gz.msgs.IMU",
            "/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan",
            "/bumperbot_controller/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist"
        ],
        remappings=[
            ("/imu", "/imu/out"),
        ]
    )
    
    return LaunchDescription([
        set_ign_resource_path,
        model_arg,
        world_name_arg,
        robot_state_publisher,
        gazebo_resource_path,
        gazebo,
        gz_spawn_entity,
        rviz,
        gz_ros2_bridge
    ])