from setuptools import find_packages, setup

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="maakit",
    version="1.0.0",
    description="Maakit - OSINT odakli cok amacli etik hackleme ve kesif araci",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Maakit",
    license="MIT",
    packages=find_packages(),
    entry_points={"console_scripts": ["maakit=maakit.__main__:main"]},
    python_requires=">=3.8",
    install_requires=[],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Topic :: Security",
        "Intended Audience :: Information Technology",
    ],
)
