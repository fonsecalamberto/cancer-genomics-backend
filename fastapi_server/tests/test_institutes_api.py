# coding: utf-8

from fastapi.testclient import TestClient


from pydantic import Field, StrictStr  # noqa: F401
from typing import List  # noqa: F401
from typing_extensions import Annotated  # noqa: F401
from cancer_genomics_api.models.institute import Institute  # noqa: F401


def test_create_institute(client: TestClient):
    """Test case for create_institute

    Create a new institute
    """
    institute = {"address":"address","name":"name","id":"046b6c7f-0b8a-43b9-b35d-6489e6daee91"}

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "POST",
    #    "/institutes",
    #    headers=headers,
    #    json=institute,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_institute_by_id(client: TestClient):
    """Test case for get_institute_by_id

    Get all institutes
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/institutes{id}".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_institutes(client: TestClient):
    """Test case for get_institutes

    Get all institutes
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/institutes",
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200

