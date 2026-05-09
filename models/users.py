from pydantic import BaseModel, EmailStr, Field, validator

class LoginForm(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    password: str = Field(..., min_length=1)

class RegisterForm(BaseModel):
    first_name: str       = Field(..., min_length=1, max_length=50)
    last_name:  str       = Field(..., min_length=1, max_length=50)
    email:      EmailStr
    username:   str       = Field(..., min_length=3, max_length=30)
    password:   str       = Field(..., min_length=8)
    confirm_password: str = Field(..., min_length=8)

    @validator('confirm_password')
    def passwords_must_match(cls, confirm, values):
        if 'password' in values and confirm != values['password']:
            raise ValueError('Passwords do not match')
        return confirm

    @validator('username')
    def username_alphanumeric(cls, v):
        if not v.replace('_', '').isalnum():
            raise ValueError('Username must be alphanumeric (underscores allowed)')
        return v.lower()