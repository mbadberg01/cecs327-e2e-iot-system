# Installation
__Prerequisites__
- Python 3.12.6
  - Newer versions may work.
- [uv](https://docs.astral.sh/uv/) (optional)
  - Recommended for automatically managing Python version/ virtual environment/ dependences
- Git
  - To clone the repository

__Cloning the Repository__
```bash
cd /some/folder/you/want/to/install/to

git clone https://github.com/mbadberg01/cecs327-assign8.git
cd cecs327-assign8
```

__(Optional) Using `uv` to sync the environment__
```shell
uv sync
```
This will automatically setup the project's virtual environment, install the required Python version (if necessary), and install additional dependencies.

# How to run
> **NOTE**: Main is broken right now!!!
__Using `uv`__ (Recommended)
```shell
uv run python main.py
```
__Manual__
> Requires Python 3.12.6 to be installed and accessible from your terminal.
```shell
python main.py
```

# Required Modules
At this time, the project only utilizes modules from Python's standard library. No additional packages need to be installed.
