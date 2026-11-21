from setuptools import find_packages, setup

package_name = 'bringup'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/bringup.launch.py']),
    ],
    install_requires=['setuptools', 'launch'],
    zip_safe=True,
    maintainer='dev',
    maintainer_email='dev@example.com',
    description='迭代1：仿真+导航+RAG+LLM+桥接总启动',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [],
    },
)