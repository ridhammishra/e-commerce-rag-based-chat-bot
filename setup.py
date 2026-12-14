from setuptools import find_packages, setup

setup(
    name = "Ecommercebot",
    version = "0.0.1",
    auther = "Ridham Mishra",
    auther_email = "ridhammishra1@gmail.com",
    packages = find_packages(),
    install_requires=[
        "langchain",
        "langchain-classic",
        "langchain-openai",
        "langchain-astradb",
        "pypdf",
        "python-dotenv",
        "Flask",
    ],
)