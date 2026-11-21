from setuptools import find_packages, setup

package_name = 'llm_agent'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dev',
    maintainer_email='dev@example.com',
    description='意图判定 + Function Calling：RAG 查询 / 导航意图分发',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'agent = llm_agent.llm_agent:main',
            'query_service = llm_agent.query_service:main',
            'cli = llm_agent.cli:main',
        ],
    },
)