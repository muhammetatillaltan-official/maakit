from setuptools import find_packages, setup

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="maakit",
    version="3.0.0",
    description="Maakit - cok amacli MULTI-TOOL: OSINT, sosyal medya (20+ platform), recon, Discord webhook (URL Sniper/Swapper), GitHub (66 arac, sifir bagimlilik)",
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
