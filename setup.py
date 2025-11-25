from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="isan-music-mir-dataset",
    version="1.0.0-alpha",
    author="Your Name",
    author_email="your-email@example.com",
    description="High-Quality MIR Dataset for Traditional Isan Music (Phin and Khaen)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/isan-music-mir-dataset",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Multimedia :: Sound/Audio :: Analysis",
        "License :: OSI Approved :: Creative Commons Attribution Share Alike 4.0 (CC-BY-SA-4.0)",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "apache-airflow>=2.7.0",
        "librosa>=0.10.0",
        "numpy>=1.24.0",
        "pandas>=2.1.0",
        "scipy>=1.11.0",
        "soundfile>=0.12.0",
        "pydub>=0.25.0",
        "yt-dlp>=2023.10.0",
        "python-dotenv>=1.0.0",
        "pyloudnorm>=0.1.0",
        "matplotlib>=3.8.0",
        "seaborn>=0.12.0",
        "scikit-learn>=1.3.0",
        "torch>=2.1.0",
        "torchaudio>=2.1.0",
        "huggingface-hub>=0.17.0",
        "datasets>=2.14.0",
        "pyyaml>=6.0.0",
    ],
)
