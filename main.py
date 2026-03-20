"""
Printzy - Printing Shop Management System
A FastAPI application for managing printing orders without a database
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime
from schemas import (
    OrderCreate, OrderResponse, OrderUpdate,
    PrintType, OrderStatus, UserRole,
    IncomeSummary
)

# Create FastAPI app
app = FastAPI(
    title="Printzy - Printing Shop Management System",
    description="Automate printing shop processes with automatic cost calculation",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (no database as per PRD requirements)
orders_db = {}  # Dictionary to store orders {order_id: order_data}
order_counter = 1  # Counter for generating order numbers
order_id_counter = 1  # Counter for simple order IDs

# Pricing configuration (as per PRD)
PRICES = {
    PrintType.BLACK_AND_WHITE: 2.00,
    PrintType.COLORED: 5.00,
    PrintType.PHOTO_PAPER: 20.00
}


def generate_order_number() -> str:
    """Generate unique order number"""
    global order_counter
    order_num = f"ORD-{order_counter:03d}"
    order_counter += 1
    return order_num


def calculate_total_cost(print_type: PrintType, num_pages: int) -> tuple[float, float]:
    """Calculate price per page and total cost"""
    price_per_page = PRICES[print_type]
    total_cost = price_per_page * num_pages
    return price_per_page, total_cost


@app.get("/", tags=["Home"])
def read_root():
    """Welcome endpoint"""
    return {
        "message": "Welcome to Printzy - Printing Shop Management System",
        "version": "1.0.0",
        "docs": "/docs",
        "description": "Automate your printing shop processes"
    }


@app.get("/health", tags=["Home"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "total_orders": len(orders_db)
    }


@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, tags=["Orders"])
def create_order(order: OrderCreate):
    """
    Accept and record a new printing order (Cashier function)
    Automatically calculates the total cost based on print type and number of pages
    """
    global order_id_counter
    
    # Generate simple order ID and order number
    order_id = str(order_id_counter)
    order_id_counter += 1
    order_number = generate_order_number()
    
    # Calculate pricing
    price_per_page, total_cost = calculate_total_cost(order.print_type, order.num_pages)
    
    # Create order record
    order_data = {
        "id": order_id,
        "order_number": order_number,
        "customer_name": order.customer_name,
        "print_type": order.print_type,
        "num_pages": order.num_pages,
        "price_per_page": price_per_page,
        "total_cost": total_cost,
        "status": OrderStatus.PENDING,
        "notes": order.notes,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    # Store in memory
    orders_db[order_id] = order_data
    
    return OrderResponse(**order_data)


@app.get("/orders", response_model=List[OrderResponse], tags=["Orders"])
def get_all_orders(
    status: Optional[OrderStatus] = None,
    print_type: Optional[PrintType] = None
):
    """
    View all existing printing orders
    Optional filters: status, print_type
    """
    orders = list(orders_db.values())
    
    # Apply filters if provided
    if status:
        orders = [o for o in orders if o["status"] == status]
    if print_type:
        orders = [o for o in orders if o["print_type"] == print_type]
    
    # Sort by creation date (newest first)
    orders.sort(key=lambda x: x["created_at"], reverse=True)
    
    return [OrderResponse(**order) for order in orders]


@app.get("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def get_order_by_id(order_id: str):
    """
    Retrieve specific order information by order ID
    """
    if order_id not in orders_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID '{order_id}' not found"
        )
    
    return OrderResponse(**orders_db[order_id])


@app.get("/orders/number/{order_number}", response_model=OrderResponse, tags=["Orders"])
def get_order_by_number(order_number: str):
    """
    Retrieve specific order information by order number
    """
    for order in orders_db.values():
        if order["order_number"] == order_number:
            return OrderResponse(**order)
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Order with number '{order_number}' not found"
    )


@app.patch("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def update_order(order_id: str, order_update: OrderUpdate):
    """
    Update order status or notes
    Cashier can update order progress
    """
    if order_id not in orders_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID '{order_id}' not found"
        )
    
    order = orders_db[order_id]
    
    # Update fields if provided
    if order_update.status is not None:
        order["status"] = order_update.status
    if order_update.notes is not None:
        order["notes"] = order_update.notes
    
    order["updated_at"] = datetime.now()
    
    return OrderResponse(**order)


@app.post("/orders/{order_id}/accept", response_model=OrderResponse, tags=["Orders"])
def accept_order(order_id: str):
    """
    Accept a pending order and start processing it (Cashier function)
    
    This is a dedicated endpoint for accepting orders.
    Changes status from 'Pending' to 'Processing'.
    """
    if order_id not in orders_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID '{order_id}' not found"
        )
    
    order = orders_db[order_id]
    
    # Check if order is in the correct status
    if order["status"] != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot accept order. Current status: {order['status']}. Only 'Pending' orders can be accepted."
        )
    
    # Accept the order by changing status to Processing
    order["status"] = OrderStatus.PROCESSING
    order["notes"] = f"{order.get('notes', '')} | Started processing".strip(" | ")
    order["updated_at"] = datetime.now()
    
    return OrderResponse(**order)


@app.post("/orders/{order_id}/complete", response_model=OrderResponse, tags=["Orders"])
def complete_order(order_id: str):
    """
    Mark an order as completed (Cashier function)
    
    This endpoint is for when the printing job is finished.
    Changes status from 'Processing' to 'Completed'.
    """
    if order_id not in orders_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID '{order_id}' not found"
        )
    
    order = orders_db[order_id]
    
    # Check if order is in the correct status
    if order["status"] != OrderStatus.PROCESSING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot complete order. Current status: {order['status']}. Only 'Processing' orders can be completed."
        )
    
    # Complete the order
    order["status"] = OrderStatus.COMPLETED
    order["notes"] = f"{order.get('notes', '')} | Ready for pickup".strip(" | ")
    order["updated_at"] = datetime.now()
    
    return OrderResponse(**order)


@app.post("/orders/{order_id}/cancel", response_model=OrderResponse, tags=["Orders"])
def cancel_order(order_id: str, reason: Optional[str] = "Customer request"):
    """
    Cancel an order (Owner/Cashier function)
    
    Can cancel orders that are 'Pending' or 'Processing'.
    Cannot cancel completed orders.
    """
    if order_id not in orders_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID '{order_id}' not found"
        )
    
    order = orders_db[order_id]
    
    # Check if order can be cancelled
    if order["status"] == OrderStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel a completed order"
        )
    
    if order["status"] == OrderStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is already cancelled"
        )
    
    # Cancel the order
    order["status"] = OrderStatus.CANCELLED
    order["notes"] = f"{order.get('notes', '')} | Cancelled: {reason}".strip(" | ")
    order["updated_at"] = datetime.now()
    
    return OrderResponse(**order)


@app.delete("/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Orders"])
def delete_order(order_id: str):
    """
    Delete an order (Owner only - helps prevent duplication issues)
    """
    if order_id not in orders_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID '{order_id}' not found"
        )
    
    del orders_db[order_id]
    return None


@app.get("/income/summary", response_model=IncomeSummary, tags=["Reports"])
def get_income_summary(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """
    Get income summary for monitoring (Owner function)
    Optional date range filtering (format: YYYY-MM-DD)
    """
    orders = list(orders_db.values())
    
    # Filter by date range if provided
    if start_date:
        start_dt = datetime.fromisoformat(start_date)
        orders = [o for o in orders if o["created_at"] >= start_dt]
    if end_date:
        end_dt = datetime.fromisoformat(end_date + "T23:59:59")
        orders = [o for o in orders if o["created_at"] <= end_dt]
    
    # Calculate summary
    total_orders = len(orders)
    total_income = sum(o["total_cost"] for o in orders)
    total_pages = sum(o["num_pages"] for o in orders)
    
    # Count by status
    status_breakdown = {
        OrderStatus.PENDING: len([o for o in orders if o["status"] == OrderStatus.PENDING]),
        OrderStatus.PROCESSING: len([o for o in orders if o["status"] == OrderStatus.PROCESSING]),
        OrderStatus.COMPLETED: len([o for o in orders if o["status"] == OrderStatus.COMPLETED]),
        OrderStatus.CANCELLED: len([o for o in orders if o["status"] == OrderStatus.CANCELLED])
    }
    
    # Count by print type
    print_type_breakdown = {
        PrintType.BLACK_AND_WHITE: len([o for o in orders if o["print_type"] == PrintType.BLACK_AND_WHITE]),
        PrintType.COLORED: len([o for o in orders if o["print_type"] == PrintType.COLORED]),
        PrintType.PHOTO_PAPER: len([o for o in orders if o["print_type"] == PrintType.PHOTO_PAPER])
    }
    
    return IncomeSummary(
        total_orders=total_orders,
        total_income=total_income,
        total_pages=total_pages,
        status_breakdown=status_breakdown,
        print_type_breakdown=print_type_breakdown,
        date_range=f"{start_date or 'all'} to {end_date or 'now'}"
    )


@app.get("/pricing", tags=["Information"])
def get_pricing():
    """
    Get current pricing information
    """
    return {
        "prices": {
            "Black and White": f"PHP {PRICES[PrintType.BLACK_AND_WHITE]:.2f} per page",
            "Colored": f"PHP {PRICES[PrintType.COLORED]:.2f} per page",
            "Photo Paper": f"PHP {PRICES[PrintType.PHOTO_PAPER]:.2f} per page"
        },
        "currency": "PHP"
    }


if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("🖨️  Printzy - Printing Shop Management System")
    print("=" * 60)
    print("Starting server...")
    print("API Documentation: http://localhost:8000/docs")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8000)
