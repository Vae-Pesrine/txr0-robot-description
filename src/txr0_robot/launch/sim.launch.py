import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (IncludeLaunchDescription, DeclareLaunchArgument,
                            RegisterEventHandler)
from launch.substitutions import LaunchConfiguration, Command
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node

def generate_launch_description():

    # Get the paths
    package_name = "txr0_robot"
    package_path = get_package_share_directory(package_name)
    gz_bridge_params_path = os.path.join(package_path, 'config', 'ros_gz_bridge.yaml')
    controller_yaml = os.path.join(package_path, 'config', 'controllers.yaml')
    rviz_config_file = os.path.join(package_path, 'rviz', 'ackerman.rviz')

    world_arg = DeclareLaunchArgument('world', default_value='empty.sdf')
    world_file = LaunchConfiguration('world')

    robot_description_path = os.path.join(package_path, 'urdf', 'robot.xacro')
    robot_description = {
        'robot_description': Command(['xacro ', robot_description_path])
    }

    # The gazebo-sim
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': ['-r -v 4 ', world_file], 'on_exit_shutdown': 'true'}.items()
    )

    robot_state_publisher_node = Node(
        package='robot_state_publisher', 
        executable='robot_state_publisher',
        parameters=[robot_description, {'use_sim_time': True}],
        output='screen'
    )
    
    spawn_model_gazebo_node = Node(
        package='ros_gz_sim', 
        executable='create',
        arguments=['-name', 'ackerman_robot', '-topic', 'robot_description', '-z', '0.5'],
        output='screen'
    )
    
    gz_bridge_node = Node(
        package='ros_gz_bridge', 
        executable='parameter_bridge',
        parameters=[{'config_file': gz_bridge_params_path}],
        output='screen'
    )

    # rviz_node = Node(
    #     package='rviz2', executable='rviz2', name='rviz2',
    #     arguments=['-d', rviz_config_file],
    #     parameters=[{'use_sim_time': True}], output='screen'
    # )


    load_jsb = Node(
        package="controller_manager", executable="spawner", 
        arguments=["joint_state_broadcaster", "--param-file", controller_yaml], output="screen"
    )

    # The PID controllers    
    load_fl_steer = Node(package="controller_manager", executable="spawner", arguments=["fl_steering_pid", "--param-file", controller_yaml], output="screen")
    load_fr_steer = Node(package="controller_manager", executable="spawner", arguments=["fr_steering_pid", "--param-file", controller_yaml], output="screen")
    load_rl_wheel = Node(package="controller_manager", executable="spawner", arguments=["rl_wheel_pid", "--param-file", controller_yaml], output="screen")
    load_rr_wheel = Node(package="controller_manager", executable="spawner", arguments=["rr_wheel_pid", "--param-file", controller_yaml], output="screen")

    # The ackermann controller
    load_ackermann = Node(
        package="controller_manager", executable="spawner", 
        arguments=["ackermann_steering_controller", "--param-file", controller_yaml], output="screen"
    )

    return LaunchDescription([
        world_arg, 
        gazebo_launch, 
        robot_state_publisher_node, 
        spawn_model_gazebo_node, 
        gz_bridge_node,

        RegisterEventHandler(event_handler=OnProcessExit(target_action=spawn_model_gazebo_node, on_exit=[load_jsb])),
        RegisterEventHandler(event_handler=OnProcessExit(target_action=load_jsb, on_exit=[load_fl_steer])),
        RegisterEventHandler(event_handler=OnProcessExit(target_action=load_fl_steer, on_exit=[load_fr_steer])),
        RegisterEventHandler(event_handler=OnProcessExit(target_action=load_fr_steer, on_exit=[load_rl_wheel])),
        RegisterEventHandler(event_handler=OnProcessExit(target_action=load_rl_wheel, on_exit=[load_rr_wheel])),
        RegisterEventHandler(event_handler=OnProcessExit(target_action=load_rr_wheel, on_exit=[load_ackermann]))
    ])