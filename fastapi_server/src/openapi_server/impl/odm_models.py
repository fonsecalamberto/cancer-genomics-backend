from beanie import Document
from src.cancer_genomics_api.models.patient import Patient
from src.cancer_genomics_api.models.sample import Sample
from src.cancer_genomics_api.models.service import Service
from src.cancer_genomics_api.models.batch_order import BatchOrder
from src.cancer_genomics_api.models.user import User


class BatchOrderDocument(Document, BatchOrder):
    pass

    class Settings:
        name = "batch_orders"


class PatientDocument(Document, Patient):
    pass

    class Settings:
        name = "patients"


class SampleDocument(Document, Sample):
    pass

    class Settings:
        name = "samples"


class ServiceDocument(Document, Service):
    pass

    class Settings:
        name = "services"

class UserDocument(Document, User):
    pass

    class Settings:
        name = "users"

# Special collection for keeping count of batches

document_models = [
    BatchOrderDocument,
    PatientDocument,
    SampleDocument,
    ServiceDocument,
    UserDocument,
]