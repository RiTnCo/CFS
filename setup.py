from setuptools import setup, find_packages

setup(
    name="CFS",
    version="0.2.0",
    packages=find_packages(),
    install_requires=[
        "folium==0.17.0",
        "geopandas==1.0.1",
        "ipykernel==6.29.5",
        "ipython==8.27.0",
        "matplotlib==3.9.2",
        "matplotlib-inline==0.1.7",
        "numpy==2.1.1",
        "pandas==2.2.3",
        "pykrige==1.7.2",
        "pyogrio==0.10.0",
        "pyparsing==3.1.4",
        "pyproj==3.7.0",
        "python-dateutil==2.9.0.post0",
        "scipy==1.14.1",
        "seaborn==0.13.2",
        "shapely==2.0.6",
        "yaspin==3.1.0",
    ],
)
