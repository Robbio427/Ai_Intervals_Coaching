from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="ai-intervals-coach",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="An AI-powered coaching system that integrates with Intervals.icu",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-intervals-coach",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.6",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.7.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "ai": [
            "openai>=1.0.0",
            "anthropic>=0.3.0",
        ],
        "web": [
            "fastapi>=0.110.0",
            "uvicorn[standard]>=0.28.0",
            "jinja2>=3.1.3",
            "aiofiles>=23.2.1",
        ],
    },
    entry_points={
        "console_scripts": [
            "ai-coach=ai_intervals_coach.cli:main",
            "ai-coach-web=ai_intervals_coach.web.app:main",
        ],
    },
)
