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
from typing_extensions import Annotated
from cancer_genomics_api.models.sample import Sample


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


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
