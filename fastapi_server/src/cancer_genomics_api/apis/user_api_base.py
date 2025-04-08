# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import Any, List
from typing_extensions import Annotated
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.user import User
from cancer_genomics_api.models.user_reference import UserReference


class BaseUserApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        print("hooo")
        super().__init_subclass__(**kwargs)
        BaseUserApi.subclasses = BaseUserApi.subclasses + (cls,)
    async def add_new_user(
        self,
        user: Annotated[User, Field(description="New user details")],
    ) -> UserReference:
        """Add new user"""
        ...


    async def delete_user(
        self,
        id: Annotated[StrictStr, Field(description="The ID of the user to retrieve")],
    ) -> None:
        """Delete user"""
        ...


    async def get_user_by_id(
        self,
        id: Annotated[StrictStr, Field(description="The ID of the user to retrieve")],
    ) -> User:
        """Get user by id"""
        ...


    async def get_users(
        self,
    ) -> List[UserReference]:
        """Get users"""
        ...


    async def update_user(
        self,
        id: Annotated[StrictStr, Field(description="The ID of the user to retrieve")],
        user: Annotated[User, Field(description="Updated user details")],
    ) -> User:
        """Update user"""
        ...
