import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
from ament_index_python.packages import get_package_share_directory
import math
import csv
import numpy as np
import os

class PurePursuitNode(Node):
    def __init__(self):
        super().__init__('pure_pursuit_node')

        # Parametros
        self.look_ahead_distance = 1.5  # [m]
        self.wheel_base = 2.75 # [m] (Prius)
        self.target_speed = 1.0  # [m/s]

        # Variables 
        self.x = None
        self.y = None
        self.yaw = None

        # Cargar trayectoria
        pkg_share = get_package_share_directory('pure_pursuit_controller')
        csv_path = os.path.join(pkg_share, 'data', 'waypoints.csv')
        self.waypoints = self.load_waypoints(csv_path)
        
        self.get_logger().info(f"{len(self.waypoints)} waypoints cargados correctamente.")

        # Suscripcion
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

        # Publicador
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Timer a 10 Hz
        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info("Nodo Pure Pursuit iniciado.")

    def load_waypoints(self, filename):
        """Cargar el archivo CSV"""
        waypoints = []
        with open(filename, 'r') as file:
            reader = csv.reader(file)
            next(reader)  # saltar encabezado
            for row in reader:
                waypoints.append((float(row[0]), float(row[1])))
        return np.array(waypoints)

    def quaternion_to_yaw(self, q):
        """Convierte un cuaternion a angulo"""
        siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1.0 - 2.0 * (q.y**2 + q.z**2)
        return math.atan2(siny_cosp, cosy_cosp)


    def odom_callback(self, msg):
        """Actualiza la posicion y orientacion"""
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        self.yaw = self.quaternion_to_yaw(msg.pose.pose.orientation)

    def control_loop(self):
        """Ejecuta el controlador Pure Pursuit"""
        if self.x is None or self.y is None or self.yaw is None:
            return  # aun no hay datos de odometría

        # Buscar el punto objetivo
        target_idx = self.search_target_index()
        tx, ty = self.waypoints[target_idx]

        # Calcular angulo al objetivo
        dx = tx - self.x
        dy = ty - self.y
        alpha = math.atan2(dy, dx) - self.yaw

        # Calcular angulo de direccion
        Ld = math.hypot(dx, dy)
        delta = math.atan2(2.0 * self.wheel_base * math.sin(alpha) / Ld, 1.0)

        # Convertir delta a velocidad angular
        omega = (self.target_speed / self.wheel_base) * math.tan(delta)

        # Publicar comando Twist
        cmd = Twist()
        cmd.linear.x = self.target_speed
        cmd.angular.z = omega
        self.cmd_pub.publish(cmd)

        self.get_logger().info(f"Objetivo: {target_idx}/{len(self.waypoints)} "
                               f"Pos=({self.x:.2f},{self.y:.2f}) "
                               f"Yaw={math.degrees(self.yaw):.1f}° "
                               f"ω={omega:.2f}")

    def search_target_index(self):
        """Encuentra el indice del waypoint objetivo segun la distancia de lookahead"""
        distances = np.hypot(self.waypoints[:,0] - self.x, self.waypoints[:,1] - self.y)
        idx = np.argmin(distances)
        for i in range(idx, len(self.waypoints)):
            if distances[i] > self.look_ahead_distance:
                return i
        return len(self.waypoints) - 1


def main(args=None):
    rclpy.init(args=args)
    node = PurePursuitNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
