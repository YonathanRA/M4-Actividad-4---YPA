--////////////////////////////////--

  Tarea de Control de Pure Pursuit

--////////////////////////////////--


Para lanzar este nodo puedes usar el launch

	ros2 launch pure_pursuit_controller pure_pursuit_controller.launch.py
	
Este lanza el path_recorder que lo guarda en el ws como Actualwaypoints.csv 
y lanza el pure_pursuit_node el cual manipula el coche para igualar la trayectoria waypoints.csv 
la cual esta guardada dentro del paquete en la carpeta data.

Recuerda antes de lanzar los nodos activar el entorno de gazebo y el prius con el paquete de git.

	ros2 launch prius_bringup gz_sim.launch.py
	

