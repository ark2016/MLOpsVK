from setuptools import setup, find_packages

setup(
    name="product_parser",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "requests>=2.28.0",
        "beautifulsoup4>=4.11.0"
    ],
    author="A.Lebedev",
    description="Пакет для парсинга информации о товарах",
)