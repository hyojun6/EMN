from pydantic import BaseModel

class CategoryResponse(BaseModel):
    category_id: int
    word: str
    model_config = {
        "from_attributes": True
    }

class CategoryCreate(BaseModel):
    word: str

class CategorySubscribe(BaseModel):
    category_id: int
    user_id: int

class CategoryUnsubscribe(BaseModel):
    category_id: int
    user_id: int

class CategorySubscribeByWord(BaseModel):
    word: str
    user_id: int

class CategoryUnsubscribeByWord(BaseModel):
    word: str
    user_id: int

class CategoryCreateAndSubscribe(BaseModel):
    word: str
    user_id: int