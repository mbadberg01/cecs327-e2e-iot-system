from pathlib import Path
import pytest
import sys


# makes it so running pytest from root can find our files
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# allows one to specify the `--dump` flag
def pytest_addoption(parser):
	parser.addoption("--dump", action="store_true", default=False)


# injects this fixture into each class so can do `self.should_dump`, if wanted/ needed
@pytest.fixture(scope="class", autouse=True)
def configure_dump(request):
	request.cls.should_dump = request.config.getoption("--dump")
