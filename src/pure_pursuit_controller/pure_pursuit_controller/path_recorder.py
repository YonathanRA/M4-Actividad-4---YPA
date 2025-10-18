import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import math
import csv
import os

class PathRecorder(Node):
    def __init__(self):
        super().__init__('path_recorder')

        # Suscripcion a /odom
        self.subscription = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        # Lista para guardar los puntos (x, y)
        self.path_points = []
        self.last_point = None
        self.distance_threshold = 0.2  # m

        # Callback para cuando el nodo se apaga
        self.get_logger().info("Nodo iniciado, grabando.")
        rclpy.get_default_context().on_shutdown(self.save_path_to_file)

    def odom_callback(self, msg):
        """Callback que se ejecuta cuando llega un mensaje de /odom."""
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y

        if self.last_point is None:
            # Primer punto
            self.path_points.append((x, y))
            self.last_point = (x, y)
            self.get_logger().info(f"({x:.2f}, {y:.2f})")
        else:
            # Calcular distancia desde el ultimo punto guardado
            distance = math.sqrt((x - self.last_point[0])**2 + (y - self.last_point[1])**2)
            if distance >= self.distance_threshold:
                self.path_points.append((x, y))
                self.last_point = (x, y)

    def save_path_to_file(self):
        """Guarda los puntos en un archivo CSV al cerrar el nodo."""
        filename = os.path.join(os.getcwd(), 'Actualwaypoints.csv')
        self.get_logger().info(f"Guardando {len(self.path_points)} puntos en {filename}...")

        try:
            with open(filename, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['x', 'y'])
                writer.writerows(self.path_points)
            self.get_logger().info("Archivo guardado correctamente.")
        except Exception as e:
            self.get_logger().error(f"Error al guardar el archivo: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = PathRecorder()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Interrupción por teclado.')
    finally:
        # Guardar puntos al cerrar
        node.save_path_to_file()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()