from setuptools import find_packages, setup

package_name = 'sina_brain'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/obi.launch.xml']),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mohammad Runiassy',
    maintainer_email='mhruniassy@yahoo.com',
    description='OB-3K brain: answers what people ask Obi.',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'answer_node = sina_brain.answer_node:main'
        ],
    },
)
