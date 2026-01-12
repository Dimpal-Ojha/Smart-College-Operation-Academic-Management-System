from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(
    prefix="/resources",
    tags=["Resources"]
)

# Temporary storage (replace with DB later)
resources = []

class Resource(BaseModel):
    name: str
    description: str

@router.get("/")
def get_resources():
    return resources

@router.post("/")
def add_resource(resource: Resource):
    resources.append(resource.dict())
    return {"message": "Resource added", "resource": resource}
