from beanie import Document
from src.cancer_genomics_api.models.batch_order import BatchOrder
from src.cancer_genomics_api.models.user import User


class BatchOrderDocument(Document, BatchOrder):
    pass

    class Settings:
        name = "batch_orders"

class UserDocument(Document, User):
    pass

    class Settings:
        name = "users"

document_models = [
    BatchOrderDocument,
    UserDocument,
]