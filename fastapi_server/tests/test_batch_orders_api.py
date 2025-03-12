# coding: utf-8

from fastapi.testclient import TestClient


from pydantic import Field, StrictStr  # noqa: F401
from typing import List  # noqa: F401
from typing_extensions import Annotated  # noqa: F401
from cancer_genomics_api.models.batch_order import BatchOrder  # noqa: F401
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference  # noqa: F401
from cancer_genomics_api.models.patient_reference import PatientReference  # noqa: F401


def test_add_new_batch(client: TestClient):
    """Test case for add_new_batch

    Add a new batch order
    """
    batch_order = {"notes":"notes","batch_code":"batchCode","order_count":0.8008281904610115,"status":"DRAFT","sending_institution":{"data":{"address":"address","name":"name"},"id":"id"},"order":[{"id":"id"},{"id":"id"}],"date_updated":"2000-01-23T04:56:07.000+00:00"}

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "POST",
    #    "/batchOrders",
    #    headers=headers,
    #    json=batch_order,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_batch_by_id(client: TestClient):
    """Test case for get_batch_by_id

    Get batch order by id
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/batchOrders/{id}".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_batch_orders(client: TestClient):
    """Test case for get_batch_orders

    Get all batch orders
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/batchOrders",
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_patients_by_batch(client: TestClient):
    """Test case for get_patients_by_batch

    Get patients by batch order
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/batchOrders/{id}/patients".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200

