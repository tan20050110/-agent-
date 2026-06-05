from pydantic import BaseModel


class APIResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: object | None = None


class Pagination(BaseModel):
    page: int = 1
    page_size: int = 20
    total: int = 0
