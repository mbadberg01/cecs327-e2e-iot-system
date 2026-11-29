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
## From a `uv` Environment __(Recommended)__

__Running the Client__
```shell
uv run python client.py
```

__Running the Server__
```shell
uv run python server.py
```

## From a Manual Python Environment 
> **Note**: `Python 3.12.6` *must* be installed **and accessible** from your terminal.

__Running the Client__
```shell
python client.py
```

__Running the Server__
```shell
python server.py
```

# Required Modules
- psycopg
