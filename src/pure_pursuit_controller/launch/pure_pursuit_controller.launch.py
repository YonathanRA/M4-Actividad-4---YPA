from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # Nodo de registro de trayectoria
    path_recorder_node = Node(
        package='pure_pursuit_controller',
        executable='path_recorder',
        name='path_recorder',
        output='screen'
    )

    # Nodo del controlador Pure Pursuit
    pure_pursuit_node = Node(
        package='pure_pursuit_controller',
        executable='pure_pursuit_node',
        name='pure_pursuit_node',
        output='screen'
    )

    return LaunchDescription([
        path_recorder_node,
        pure_pursuit_node
    ])
