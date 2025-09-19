"""
Setup script for Drowsiness Detection System
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="drowsiness-detection",
    version="1.0.0",
    author="RACHIT KUSHWAHA",
    author_email="your.email@example.com",
    description="A real-time drowsiness detection system using computer vision",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/RACHIT-KUSHWAHA/DrowsinessDetection",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: Microsoft :: Windows",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    keywords="drowsiness detection, computer vision, driver safety, opencv, mediapipe",
    project_urls={
        "Bug Reports": "https://github.com/RACHIT-KUSHWAHA/DrowsinessDetection/issues",
        "Source": "https://github.com/RACHIT-KUSHWAHA/DrowsinessDetection",
        "Documentation": "https://github.com/RACHIT-KUSHWAHA/DrowsinessDetection#readme",
    },
)