from setuptools import find_packages, setup

package_name = 'nav_autonoma'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Enzo Piol Cerutti',
    maintainer_email='enzopiolcerutti@users.noreply.github.com',
    description='Navegação autônoma no labirinto do culling_games',
    license='MIT',
    entry_points={
        'console_scripts': [
            'parte1 = nav_autonoma.parte1:main',
            'parte2 = nav_autonoma.parte2:main',
        ],
    },
)
