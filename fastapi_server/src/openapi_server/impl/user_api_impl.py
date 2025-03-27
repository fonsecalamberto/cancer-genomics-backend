from datetime import datetime
from typing import List
from src.cancer_genomics_api.apis.user_api import BaseUserApi
from src.cancer_genomics_api.models.user import User
from src.cancer_genomics_api.models.user_reference import UserReference
from src.openapi_server.impl.odm_models import UserDocument

class UserApiImpl(BaseUserApi):
    """
    Implementation of the Batch Orders API
    """

    async def add_new_user(self, user: User) -> UserReference:
        """
        Add a new user to the system

        Args:
            user (User): User information to add

        Returns:
            UserReference: A reference to the user object
        """

        new_user = UserDocument(
            **user.__dict__,
            emailVerified=False,
            createDate=datetime.now()
        )
        result = await new_user.save()
        user_ref = UserReference(id=str(result.id), data=result.model_dump())

        return user_ref
    
    async def delete_user(self, id: str):
        """
        Delete a user from the system

        Args:
            id (str): The ID of the user to be deleted
        """
        user = await UserDocument.get(id)

        if user is not None:
            await user.delete()

        return
    
    async def get_user_by_id(self, id: str) -> User:
        """
        Retrieves a user's data from the system

        Args:
            id (str): The ID of the user

        Returns:
            User: The user's data
        """
        user = await UserDocument.get(id)

        return user
    
    async def get_users(self) -> List[UserReference]:
        """
        Retrieves all user data from the system

        Returns:
            List[UserReference]: A list of references to all users
        """
        result = await UserDocument.aggregate([
            {
                "$match": {}
            },
            {
                "$project": {
                    "id": 1,
                    "data": {
                        "$setField": {
                            "field": "id",
                            "input": "$$ROOT",
                            "value": "$$REMOVE"
                        }
                    }
                }
            }
        ], projection_model=UserReference)

        return result
    
    async def update_user(self, id, user) -> User:
        """
        Updates the date of one user in the system

        Args:
            id (_type_): The id of the user
            user (_type_): The data to update

        Returns:
            User: The newly saved user data
        """
        new_user = UserDocument(id=id, **user)
        result = await new_user.replace()
        
        return result