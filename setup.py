#!/usr/bin/env python3
"""
Setup script для проекта валидатора
"""

from setuptools import setup, find_packages
from pathlib import Path

# Чтение README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="web-project-validator",
    version="2.0.0",
    author="Ваше Имя",
    author_email="ваш.email@example.com",
    description="Кроссплатформенный валидатор веб-проектов",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/ваш-username/project-validator",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.6",
    entry_points={
        "console_scripts": [
            "validate-project=project_lint:main",
            "install-validator-hooks=install_hooks:main",
            "generate-docs=generate_docs:main",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/ваш-username/project-validator/issues",
        "Source": "https://github.com/ваш-username/project-validator",
    },
)