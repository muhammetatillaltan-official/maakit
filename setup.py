from setuptools import find_packages, setup

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="maakit",
    version="2.0.0",
    description="Maakit - OSINT odakli cok amacli kesif ve guvenlik araci (40 arac, sifir bagimlilik)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Maakit",
    license="MIT",
    packages=find_packages(),
    entry_points={"console_scripts": ["maakit=maakit.__main__:main"]},
    python_requires=">=3.8",
    install_requires=[],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Information Technology",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Security",
    ],
)
