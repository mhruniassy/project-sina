from setuptools import find_packages, setup

package_name = 'sina_voice'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/sounds', ['sounds/laugh.wav']),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mohammad Runiassy',
    maintainer_email='mhruniassy@yahoo.com',
    description='OB-3K voice: says text out loud and hears what people say.',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'speak_node = sina_voice.speak_node:main',
            'listen_node = sina_voice.listen_node:main',
        ],
    },
)
