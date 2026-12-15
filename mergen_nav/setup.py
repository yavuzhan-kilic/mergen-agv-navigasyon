import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'mergen_nav'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*')),
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Yavuzhan Kılıç',
    maintainer_email='182745435+yavuzhan-kilic@users.noreply.github.com',
    description='Mergen Pars AGV ödevi: TurtleBot3 ile SLAM Toolbox ve Nav2',
    license='MIT',
    tests_require=['pytest'],
    entry_points={'console_scripts': ['waypoint_gezgini = mergen_nav.waypoint_gezgini:main']},
)
