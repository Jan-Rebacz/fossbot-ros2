from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    image_topic_arg = DeclareLaunchArgument(
        'image_topic',
        default_value='/camera/image_raw',
        description='Temat kamery (/camera/image_raw dla Gazebo lub /image_raw dla USB)'
    )

    return LaunchDescription([
        image_topic_arg,
        Node(
            package='fossbot_interface',
            executable='click_controller',
            name='click_controller',
            output='screen',
            parameters=[{
                'forward_speed': 0.3,
                'backward_speed': -0.3,
                'cmd_vel_topic': '/cmd_vel',
                'image_topic': LaunchConfiguration('image_topic')
            }]
        ),
        Node(
            package='fossbot_interface',
            executable='dashboard_node',
            name='dashboard_node',
            output='screen',
            parameters=[{
                'history_length': 120,
                'cmd_vel_topic': '/cmd_vel'
            }]
        )
    ])
