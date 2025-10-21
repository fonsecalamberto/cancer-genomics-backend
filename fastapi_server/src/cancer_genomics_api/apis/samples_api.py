# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from cancer_genomics_api.apis.samples_api_base import BaseSamplesApi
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
from typing import List
from typing_extensions import Annotated
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.sample import Sample
from cancer_genomics_api.models.sample_reference import SampleReference


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.get(
    "/samples",
    responses={
        200: {"model": List[SampleReference], "description": "List of all samples"},
        404: {"model": MessageResponse, "description": "Not found"},
    },
    tags=["Samples"],
    summary="Get all samples",
    response_model_by_alias=True,
)
async def get_all_samples(
) -> List[SampleReference]:
    """Retrieve all samples in the system"""
    if not BaseSamplesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseSamplesApi.subclasses[0]().get_all_samples()


@router.get(
    "/samples/{id}",
    responses={
        200: {"model": Sample, "description": "OK"},
    },
    tags=["Samples"],
    summary="Get sample by id",
    response_model_by_alias=True,
)
async def get_sample_by_id(
    id: Annotated[StrictStr, Field(description="Sample ID")] = Path(..., description="Sample ID"),
) -> Sample:
    """Get sample by id"""
    if not BaseSamplesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseSamplesApi.subclasses[0]().get_sample_by_id(id)
