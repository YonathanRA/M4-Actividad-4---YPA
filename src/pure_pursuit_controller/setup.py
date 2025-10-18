from setuptools import find_packages, setup
from glob import glob
import os

package_name = 'pure_pursuit_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),

        (os.path.join('share', package_name,'launch'), glob('launch/*')),
        (os.path.join('share', package_name,'data'), glob('data/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yra',
    maintainer_email='yra@todo.todo',
    description='Si',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'pure_pursuit_node = pure_pursuit_controller.pure_pursuit_node:main',
            'path_recorder = pure_pursuit_controller.path_recorder:main',
        ],
    },
)
