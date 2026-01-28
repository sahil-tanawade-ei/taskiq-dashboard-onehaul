from setuptools import setup, find_packages

setup(
    name="taskiq-dashboard",
    version="0.1.0",
    description="Taskiq Dashboard",
    author="Sahil Tanawade",
    author_email="sahil.tanawade@eagleinbrit.com",
    package_dir={"": "."},
    packages=find_packages(where="."),
    include_package_data=True,
    install_requires=[
        "alembic>=1.16.4",
        "aiosqlite>=0.20.0",
        "asyncpg>=0.30.0",
        "dishka>=1.6.0",
        "fastapi>=0.115.0",
        "httpx>=0.28.1",
        "jinja2>=3.1.4",
        "pydantic>=2.11.7",
        "pydantic-settings>=2.10.1",
        "sqlalchemy[asyncio]>=2.0.41",
        "taskiq>=0.12.1",
        "uvicorn>=0.30.0",
    ],
    python_requires=">=3.12.3",
    classifiers=[
        "Programming Language :: Python :: 3.13",
        "Framework :: FastAPI",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)