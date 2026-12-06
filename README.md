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

git clone https://github.com/mbadberg01/cecs327-e2e-iot-system.git
cd cecs327-e2e-iot-system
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
uv run python src/client.py
```

__Running the Server__
```shell
uv run python src/server.py
```

## From a Manual Python Environment 
> **Note**: `Python 3.12.6` *must* be installed **and accessible** from your terminal.

__Running the Client__
```shell
python src/client.py
```

__Running the Server__
```shell
python src/server.py
```

# Required Modules
- psycopg

# Additional information!

## How the System Connects
The `client` directly connects to a working `server`.

The `server` has a `ResponseHandler` object that handles an incoming request from a `client`.

Should the request be a valid query, then the `ResponseHandler` gives it to its dedicated `QueryService` object who then processes the query.

The `QueryService` has two linked database URLs. The `local` and `remote` database connections. These are configured in the `db-config.json` which is generated during
the first run or manually created.

`local_url` defines the local database url to query for local requests.
`remote_url` defines the remote database url to query for remote requests, as needed.

Queries are made to these sources, aggregated by the `QueryService`, processed for the necessary query (ex: averaging) and then returned to the `client` in a JSON-format.
Similar to typical REST APIs.

## How Distributed Query Processing was Implemented
Well, we had the `client` who wanted the data send it to the server.
The `server` then proceeded to query the necessary databases for data needed for the `server`'s query function (ex: averaging).

## Query Completeness?
We originally had a function which could determine the cutoff date, but we elected for a hard-coded solution whilst debugging and that was the final one left in.

## How DataNiz Metadata/ Data-Sharing Were Used
We used UUID of each device to build our `device_metada.py` mappings.

# AI Disclosure
AI tools were used in the development of this project.

This was to assist with iteration, identifying errors, and workshop the API format/ approach we ultimately used.

The overall project structure and implementation remains our own. However, AI-assitance in suggestions and feedback most certainly influenced development decisions.
As such, those contributions should be acknowledged, wethinks. (methinks?)
