"""
Data models and schemas for Printzy
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime
from enum import Enum


class PrintType(str, Enum):
    """Print quality types with their prices"""
    BLACK_AND_WHITE = "Black and White"
    COLORED = "Colored"
    PHOTO_PAPER = "Photo Paper"


class OrderStatus(str, Enum):
    """Order status states"""
    PENDING = "Pending"
    PROCESSING = "Processing"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class UserRole(str, Enum):
    """User roles in the system"""
    OWNER = "Owner"
    CASHIER = "Cashier"
    CLIENT = "Client"


class OrderCreate(BaseModel):
    """Schema for creating a new order"""
    customer_name: str = Field(..., min_length=1, description="Name of the customer")
    print_type: PrintType = Field(..., description="Type of print quality")
    num_pages: int = Field(..., gt=0, description="Number of pages to print (must be greater than 0)")
    notes: Optional[str] = Field(None, description="Additional notes or instructions")
    
    class Config:
        json_schema_extra = {
            "example": {
                "customer_name": "Juan Dela Cruz",
                "print_type": "Black and White",
                "num_pages": 50,
                "notes": "Urgent - needed by 3 PM"
            }
        }


class OrderUpdate(BaseModel):
    """Schema for updating an existing order"""
    status: Optional[OrderStatus] = Field(None, description="New status for the order")
    notes: Optional[str] = Field(None, description="Updated notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "Completed",
                "notes": "Printed and ready for pickup"
            }
        }


class OrderResponse(BaseModel):
    """Schema for order response"""
    id: str
    order_number: str
    customer_name: str
    print_type: PrintType
    num_pages: int
    price_per_page: float
    total_cost: float
    status: OrderStatus
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "1",
                "order_number": "ORD-001",
                "customer_name": "Juan Dela Cruz",
                "print_type": "Black and White",
                "num_pages": 50,
                "price_per_page": 2.00,
                "total_cost": 100.00,
                "status": "Pending",
                "notes": "Urgent - needed by 3 PM",
                "created_at": "2026-03-06T10:30:00",
                "updated_at": "2026-03-06T10:30:00"
            }
        }


class IncomeSummary(BaseModel):
    """Schema for income summary report"""
    total_orders: int
    total_income: float
    total_pages: int
    status_breakdown: Dict[str, int]
    print_type_breakdown: Dict[str, int]
    date_range: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_orders": 25,
                "total_income": 3500.00,
                "total_pages": 1250,
                "status_breakdown": {
                    "Pending": 5,
                    "Processing": 3,
                    "Completed": 15,
                    "Cancelled": 2
                },
                "print_type_breakdown": {
                    "Black and White": 18,
                    "Colored": 5,
                    "Photo Paper": 2
                },
                "date_range": "2026-03-01 to 2026-03-06"
            }
        }
