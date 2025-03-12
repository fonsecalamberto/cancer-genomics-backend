# coding: utf-8

from fastapi.testclient import TestClient


from pydantic import Field, StrictStr  # noqa: F401
from typing_extensions import Annotated  # noqa: F401
from cancer_genomics_api.models.patient import Patient  # noqa: F401
from cancer_genomics_api.models.patient_reference import PatientReference  # noqa: F401


def test_add_new_patient(client: TestClient):
    """Test case for add_new_patient

    Add a new patient
    """
    patient = {"first_name":"firstName","last_name":"lastName","sex":"Male","middle_name":"middleName","suffix":"suffix","birth_date":"2000-01-23","samples":[{"id":"id"},{"id":"id"}],"patient_code":"patientCode"}

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "POST",
    #    "/patients",
    #    headers=headers,
    #    json=patient,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_patient_by_id(client: TestClient):
    """Test case for get_patient_by_id

    Get patient by id
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/patients/{id}".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200

