# coding: utf-8

from fastapi.testclient import TestClient


from pydantic import Field, StrictStr  # noqa: F401
from typing import Any, List  # noqa: F401
import pytest
from typing_extensions import Annotated  # noqa: F401
from cancer_genomics_api.models.user import User  # noqa: F401
from cancer_genomics_api.models.user_reference import UserReference


def test_add_new_user(client: TestClient):
    """Test case for add_new_user

    Create a new user
    """
    user = {"first_name":"firstName","last_name":"lastName","email_verified":True,"avatar_url":"avatarURL","email":"email","create_date":"2000-01-23T04:56:07.000+00:00"}

    headers = {
    }
    # uncomment below to make a request
    response = client.request(
       "POST",
       "/users",
       headers=headers,
       json=user,
    )

    print(response.content)

    # uncomment below to assert the status code of the HTTP response
    # assert response.status_code == 200


def test_delete_user(client: TestClient):
    """Test case for delete_user

    Delete user
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "DELETE",
    #    "/users/{id}".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_user_by_id(client: TestClient):
    """Test case for get_user_by_id

    Get a single user by ID
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/users/{id}".format(id='id_example'),
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_get_users(client: TestClient):
    """Test case for get_users

    Get user details
    """

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "GET",
    #    "/users",
    #    headers=headers,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200


def test_update_user(client: TestClient):
    """Test case for update_user

    Update user details
    """
    user = {"first_name":"firstName","last_name":"lastName","email_verified":1,"avatar_url":"avatarURL","email":"email","create_date":"2000-01-23T04:56:07.000+00:00"}

    headers = {
    }
    # uncomment below to make a request
    #response = client.request(
    #    "PUT",
    #    "/users/{id}".format(id='id_example'),
    #    headers=headers,
    #    json=user,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200

