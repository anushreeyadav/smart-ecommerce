from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str = Field(
        ...,
        min_length=2,
        max_length=255,
    )

    description: Optional[str] = None

    price: Decimal = Field(
        ...,
        gt=0,
    )

    stock: int = Field(
        ...,
        ge=0,
    )

    images: List[str] = Field(
        default_factory=list,
    )


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=255,
    )

    description: Optional[str] = None

    price: Optional[Decimal] = Field(
        default=None,
        gt=0,
    )

    stock: Optional[int] = Field(
        default=None,
        ge=0,
    )

    images: Optional[List[str]] = None


class ProductResponse(BaseModel):
    id: str

    name: str

    description: Optional[str]

    price: Decimal

    stock: int

    images: List[str]

    created_at: datetime

    updated_at: datetime

    class Config:
        from_attributes = True