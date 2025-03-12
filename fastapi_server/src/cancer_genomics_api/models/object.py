# src/cancer_genomics_api/models/object.py
from pydantic import BaseModel, StrictStr

class object(BaseModel):
    """
    Workaround for OpenAPI Generator issue with ObjectID references
    """
    value: StrictStr