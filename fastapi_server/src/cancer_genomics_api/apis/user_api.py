# coding: utf-8

import inspect
import sys
from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from cancer_genomics_api.apis.user_api_base import BaseUserApi
import openapi_server.impl

from fastapi import (  # noqa: F401
    APIRouter,
    Body,
    Cookie,
    Depends,
    Form,
    Header,
    HTTPException,
    Path,
    Query,
    Response,
    Security,
    status,
)

from cancer_genomics_api.models.extra_models import TokenModel  # noqa: F401
from pydantic import Field, StrictStr
from typing import Any, List
from typing_extensions import Annotated
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.user import User
from cancer_genomics_api.models.user_reference import UserReference


router = APIRouter()

# this starts to import all the implementation files
ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)
    # print(name)
    # for x in dir(sys.modules[name]):
    #     thing = None
    #     print("yip " + x)
    #     if hasattr(eval(name), x):
    #         thing = eval(name+ "." +x)
    #     if(inspect.isclass(thing)):
    #         print(thing.__name__ + " - " + str(thing.mro()))


@router.post(
    "/users",
    responses={
        201: {"model": UserReference, "description": "User created"},
    },
    tags=["User"],
    summary="Create a new user",
    response_model_by_alias=True,
)
async def add_new_user(
    user: Annotated[User, Field(description="New user details")] = Body(None, description="New user details"),
) -> UserReference:
    """Add new user"""
    print("WAHHHHHHHHHH")
    print(BaseUserApi.mro())
    if not BaseUserApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseUserApi.subclasses[0]().add_new_user(user)


@router.delete(
    "/users/{id}",
    responses={
        204: {"description": "User deleted"},
        404: {"model": MessageResponse, "description": "Not found"},
    },
    tags=["User"],
    summary="Delete user",
    response_model_by_alias=True,
)
async def delete_user(
    id: Annotated[StrictStr, Field(description="The ID of the user to retrieve")] = Path(..., description="The ID of the user to retrieve"),
) -> None:
    """Delete user"""
    if not BaseUserApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseUserApi.subclasses[0]().delete_user(id)


@router.get(
    "/users/{id}",
    responses={
        200: {"model": User, "description": "User details retrieved"},
        404: {"model": MessageResponse, "description": "Not found"},
    },
    tags=["User"],
    summary="Get a single user by ID",
    response_model_by_alias=True,
)
async def get_user_by_id(
    id: Annotated[StrictStr, Field(description="The ID of the user to retrieve")] = Path(..., description="The ID of the user to retrieve"),
) -> User:
    """Get user by id"""
    if not BaseUserApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseUserApi.subclasses[0]().get_user_by_id(id)


@router.get(
    "/users",
    responses={
        200: {"model": List[UserReference], "description": "User details retrieved"},
        404: {"description": "User not found"},
    },
    tags=["User"],
    summary="Get user details",
    response_model_by_alias=True,
)
async def get_users(
) -> List[UserReference]:
    """Get users"""
    if not BaseUserApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseUserApi.subclasses[0]().get_users()


@router.put(
    "/users/{id}",
    responses={
        200: {"model": User, "description": "User details updated"},
        404: {"model": MessageResponse, "description": "Not found"},
    },
    tags=["User"],
    summary="Update user details",
    response_model_by_alias=True,
)
async def update_user(
    id: Annotated[StrictStr, Field(description="The ID of the user to retrieve")] = Path(..., description="The ID of the user to retrieve"),
    user: Annotated[User, Field(description="Updated user details")] = Body(None, description="Updated user details"),
) -> User:
    """Update user"""
    if not BaseUserApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseUserApi.subclasses[0]().update_user(id, user)
