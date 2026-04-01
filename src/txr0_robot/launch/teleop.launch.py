from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # The teleop node to control the robot
    teleop_node = Node(
        package='teleop_twist_keyboard',
        executable='teleop_twist_keyboard',
        name='teleop_node',
        prefix='xterm -e'
    )
    
    # Turn the /cmd_vel to the stamped msgs
    twist_stamper_node = Node(
        package='twist_stamper',
        executable='twist_stamper',
        name='twist_stamper',
        parameters=[{'use_sim_time': True}],  
        remappings=[
            ('/cmd_vel_in', '/cmd_vel'),
            ('/cmd_vel_out', '/ackermann_steering_controller/reference')
        ]
    )

    return LaunchDescription([
        teleop_node,
        twist_stamper_node
    ])