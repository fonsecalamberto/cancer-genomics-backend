from pymongo import MongoClient
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from fastapi_server.config import ServerSettings
from src.cancer_genomics_api.main import app as application

settings = ServerSettings()


@pytest.fixture
def app() -> FastAPI:
    application.dependency_overrides = {}

    return application


@pytest.fixture
def client(app) -> TestClient:
    return TestClient(app)


# i give up on figuring this out for now see the following for reference:
# https://stackoverflow.com/questions/78243028/difficult-to-run-pytest-with-a-fastapi-and-odm-beanie-i-get-the-error-beanie-e
# 

@pytest.fixture(autouse=True)
async def db_client(scope="session"):
    # Initialize test database before running any tests
    mongo_client = MongoClient('mongodb://{}:{}@{}:{}/'.format(settings.main_db_username,
                                                                settings.main_db_password,
                                                                settings.main_db_host,
                                                                settings.main_db_port))

    yield mongo_client

    mongo_client.close()


@pytest.fixture
def client(db_client):
    with TestClient(app) as c:
        yield c

    for collection in db_client['cancer-genomics-test'].list_collection_names():
        db_client['cancer-genomics-test'][collection].delete_many({})