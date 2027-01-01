from setuptools import find_packages, setup

package_name = 'sina_vision'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mohammad Runiassy',
    maintainer_email='mhruniassy@yahoo.com',
    description='OB-3K vision: sees who is in front of Obi and where they are.',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'face_node = sina_vision.face_node:main',
        ],
    },
)
