from setuptools import find_packages, setup

package_name = 'robot_vision'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yyj',
    maintainer_email='yyj@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'color_detect = robot_vision.color_detect:main',
            'main_node = robot_vision.main_node:main',
            'state_machine = robot_vision.state_machine:main',
            'perception = robot_vision.perception:main',
            'controller = robot_vision.controller:main',
            'vision_node = robot_vision.vision_node:main',
            'behavior_node = robot_vision.behavior_node:main',
            'control_node = robot_vision.control_node:main',
        ],
    },
)
