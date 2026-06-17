from setuptools import setup, find_packages

setup(
    name="voxscribe",
    version="0.1.0",
    description="VoxScribe: Out-of-the-box Russian/Multilingual video transcription normalizer",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="andresf091 + antigravity code assistant",
    packages=find_packages(),
    install_requires=[
        "torch>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "voxscribe=voxscribe.cli:main",
        ],
    },
    python_requires=">=3.8",
)
