from pydantic import BaseModel

class SubCategoryCreate(BaseModel):
    user_id: int
    category_id: int

class SubCategoryDelete(BaseModel):
    user_id: int
    category_id: int

class SubCategoryResponse(BaseModel):
    user_id: int
    category_id: int