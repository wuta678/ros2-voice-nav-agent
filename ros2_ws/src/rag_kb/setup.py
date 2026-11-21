from setuptools import find_packages, setup

package_name = 'rag_kb'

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
    description='RAG 知识库：Ollama 嵌入 + ChromaDB 持久化与检索',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'rag_node = rag_kb.rag_node:main',
            'kb_builder = rag_kb.kb_builder:main',
        ],
    },
)