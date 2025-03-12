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
from typing import List, Optional
from typing_extensions import Annotated
from cancer_genomics_api.models.add_new_sample400_response import AddNewSample400Response
from cancer_genomics_api.models.sample import Sample


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/samples",
    responses={
        201: {"model": Sample, "description": "Sample created"},
        400: {"model": AddNewSample400Response, "description": "Bad request"},
    },
    tags=["Samples"],
    summary="Create a new sample",
    response_model_by_alias=True,
)
async def add_new_sample(
    sample: Annotated[Sample, Field(description="New sample details")] = Body(None, description="New sample details"),
) -> Sample:
    """Add new sample"""
    if not BaseSamplesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseSamplesApi.subclasses[0]().add_new_sample(sample)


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


@router.get(
    "/samples",
    responses={
        200: {"model": List[Sample], "description": "OK"},
    },
    tags=["Samples"],
    summary="Get samples",
    response_model_by_alias=True,
)
async def get_samples(
    query: Annotated[Optional[StrictStr], Field(description="Query")] = Query(None, description="Query", alias="query"),
) -> List[Sample]:
    """Get samples"""
    if not BaseSamplesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseSamplesApi.subclasses[0]().get_samples(query)
