from pydantic import BaseModel, Field
from typing import List


class RegisterRequest(BaseModel):
    username: str = Field(..., example="sheeba")
    password: str = Field(..., example="a-strong-password")


class LoginRequest(BaseModel):
    username: str = Field(..., example="sheeba")
    password: str = Field(..., example="a-strong-password")


class NegotiationRequest(BaseModel):
    city: str = Field(..., example="Pune")
    population: str = Field(..., example="3.5 lakh")
    total_budget_crore: float = Field(..., example=10)
    problems: List[str] = Field(
        ...,
        example=[
            "High air pollution",
            "Water shortage",
            "Low literacy",
            "Poor healthcare",
            "High unemployment",
        ],
    )
