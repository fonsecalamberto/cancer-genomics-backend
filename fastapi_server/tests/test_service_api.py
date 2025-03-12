# coding: utf-8

from fastapi.testclient import TestClient


from pydantic import Field, StrictStr  # noqa: F401
from typing import List  # noqa: F401
from typing_extensions import Annotated  # noqa: F401
from cancer_genomics_api.models.add_new_sample400_response import AddNewSample400Response  # noqa: F401
from cancer_genomics_api.models.service import Service  # noqa: F401
from cancer_genomics_api.models.service_reference import ServiceReference  # noqa: F401


def test_add_new_service(client: TestClient):
    """Test case for add_new_service

    Create a new service
    """
    service = {"price":0.8008281904610115,"name":"name","answers":"{}"}

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "POST",
    #    "/services",
    #    headers=headers,
    #    json=service,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_delete_service_by_id(client: TestClient):
    """Test case for delete_service_by_id

    Delete a service by ID
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "DELETE",
    #    "/services/{id}".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_service_by_id(client: TestClient):
    """Test case for get_service_by_id

    Get a service by ID
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/services/{id}".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_services(client: TestClient):
    """Test case for get_services

    Get all services
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/services",
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_update_service(client: TestClient):
    """Test case for update_service

    Update a service by ID
    """
    service = {"price":0.8008281904610115,"name":"name","answers":"{}"}

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "PUT",
    #    "/services/{id}".format(id='id_example'),
    #    headers=headers,
    #    json=service,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200

