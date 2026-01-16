from pydantic import BaseModel

class MovieCreate(BaseModel):
    title:str
    rating:float
    year:int

class MovieShow(MovieCreate):
    id:int
    class Config():
        from_attribute=True        

class UserAuth(BaseModel):
    username: str
    password: str
    role: str = "user"