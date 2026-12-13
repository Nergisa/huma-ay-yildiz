import os
from glob import glob

from setuptools import setup

package_name = 'ay_yildiz_gemi'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.world')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Nergis Sezgin',
    maintainer_email='nergssezgin@gmail.com',
    description='HUMA Otonomi: Gazebo icinde gemi ile Ay-Yildiz rotasi cizimi',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'hilal_node = ay_yildiz_gemi.hilal_node:main',
            'yildiz_node = ay_yildiz_gemi.yildiz_node:main',
            'iz_node = ay_yildiz_gemi.iz_node:main',
        ],
    },
)