from pydantic import BaseModel, Field

class ProductUpdatePayload(BaseModel):
    product_id: str = Field(..., description="ID of the product")
    name: str
    description: str
    category: str
    price: float