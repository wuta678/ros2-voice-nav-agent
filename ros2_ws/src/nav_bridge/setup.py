from setuptools import find_packages, setup

package_name = 'nav_bridge'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/config', ['config/locations.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dev',
    maintainer_email='dev@example.com',
    description='地点名解析 + Nav2 NavigateToPose 桥接',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'nav_bridge = nav_bridge.nav_bridge:main',
        ],
    },
)