# coding: utf-8

from fastapi.testclient import TestClient


from pydantic import Field, StrictStr  # noqa: F401
from typing import List, Optional  # noqa: F401
from typing_extensions import Annotated  # noqa: F401
from cancer_genomics_api.models.new_order import NewOrder  # noqa: F401
from cancer_genomics_api.models.order import Order  # noqa: F401
from cancer_genomics_api.models.order_reference import OrderReference  # noqa: F401


def test_add_new_order(client: TestClient):
    """Test case for add_new_order

    Add a new order
    """
    new_order = {"patient":{"data":{"first_name":"firstName","last_name":"lastName","sex":"Male","middle_name":"middleName","suffix":"suffix","birth_date":"2000-01-23","samples":[{"id":"id"},{"id":"id"}],"patient_code":"patientCode"},"id":"id"},"service":{"data":{"price":0.8008281904610115,"name":"name","answers":"{}"},"id":"id"},"order_code":"orderCode","sample":{"sample_collection_date":"2000-01-23T04:56:07.000+00:00","patient":{"data":{"first_name":"firstName","last_name":"lastName","sex":"Male","middle_name":"middleName","suffix":"suffix","birth_date":"2000-01-23","samples":[{"id":"id"},{"id":"id"}],"patient_code":"patientCode"},"id":"id"},"service":{"data":{"price":0.8008281904610115,"name":"name","answers":"{}"},"id":"id"},"sample_code":"sampleCode","batch_order":{"data":{"notes":"notes","batch_code":"batchCode","order_count":0.8008281904610115,"status":"DRAFT","sending_institution":{"data":{"address":"address","name":"name"},"id":"id"},"order":[{"id":"id"},{"id":"id"}],"date_updated":"2000-01-23T04:56:07.000+00:00"},"id":"id"},"sample_type":"Blood","status":"FOR RECEIVING","sample_barcode":"sampleBarcode"},"status":"DRAFT"}

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "POST",
    #    "/orders",
    #    headers=headers,
    #    json=new_order,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_order_by_id(client: TestClient):
    """Test case for get_order_by_id

    Get orders by id
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/orders/{id}".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_orders(client: TestClient):
    """Test case for get_orders

    Get orders
    """
    params = [("query", 'query_example')]
    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/orders",
    #    headers=headers,
    #    params=params,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200

