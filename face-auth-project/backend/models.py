from pydantic import BaseModel

class RegisterResponse(BaseModel):
    status: str
    message: str

class LoginResponse(BaseModel):
    status: str
    message: str

class IdentifyResponse(BaseModel):
    status: str
    message: str
    name: str | None = None
    distance: float | None = None