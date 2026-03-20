# 🖨️ Printzy - Printing Shop Management System

A FastAPI-based application for automating printing shop processes, helping manage orders and calculations efficiently.

## 📋 Overview

Printzy eliminates manual recording and computation errors by automatically:
- Recording printing orders
- Calculating printing costs based on quality type
- Tracking order status
- Providing income summaries for monitoring

**No database required** - all data is stored temporarily in memory for conceptualization purposes.

## ✨ Features

### Core Requirements (Per PRD)
✅ **Accept and Record Orders** - Cashiers can create new printing orders  
✅ **Automatic Cost Calculation** - System automatically computes total cost  
✅ **Pricing by Print Type**:
- Black and White: **PHP 2.00 per page**
- Colored: **PHP 5.00 per page**
- Photo Paper: **PHP 20.00 per page**

✅ **View All Orders** - See all existing printing orders with filters  
✅ **Retrieve Specific Orders** - Search by order ID or order number  
✅ **Income Monitoring** - Summary reports for owners to track income

### User Roles
- 👔 **Owner** - Monitors orders and income summaries
- 💰 **Cashier** - Records customer orders and processes payments
- 👤 **Client** - Customers who request printing services

## 🚀 Quick Start

### Prerequisites
- **Python 3.8 or higher** installed on your system
- **pip** (comes with Python)

### Installation & Running

1. **Open Command Prompt or PowerShell**

2. **Navigate to the project folder:**
   ```bash
   cd c:\Printing_Management
   ```

3. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python main.py
   ```

5. **Access the application:**
   - API Server: http://localhost:8000
   - **Interactive Documentation**: http://localhost:8000/docs ⭐
   - Alternative Docs: http://localhost:8000/redoc

**That's it!** The server is now running and ready to accept orders.

To stop the server, press `Ctrl + C` in the terminal.

---

## 📖 How to Use

### 🚀 Quick Method: Order Management Script (Easiest!)

**For the simplest experience, use the interactive management script:**

1. Start the server in one terminal:
   ```bash
   python main.py
   ```

2. Open another terminal and run:
   ```bash
   python manage_orders.py
   ```

This gives you an easy menu to:
- ➕ Create new orders
- 📋 View pending orders
- ✅ Accept and process orders
- ✔️ Complete orders
- 📊 View all orders

**No need to remember commands!** Just follow the menu.

---

### Method 1: Using the Interactive API Documentation 🌟

This is the **easiest way** to test the API:

1. Open your browser and go to: **http://localhost:8000/docs**

2. You'll see a beautiful interactive interface with all endpoints

3. Click on any endpoint (e.g., `POST /orders`) to expand it

4. Click **"Try it out"** button

5. Fill in the request body (example provided)

6. Click **"Execute"**

7. See the response immediately below!

### Method 2: Using cURL (Command Line)

#### 1️⃣ Create a New Order

```bash
curl -X POST "http://localhost:8000/orders" ^
  -H "Content-Type: application/json" ^
  -d "{\"customer_name\":\"Juan Dela Cruz\",\"print_type\":\"Black and White\",\"num_pages\":50,\"notes\":\"Urgent order\"}"
```

**Response:**
```json
{
  "id": "1",
  "order_number": "ORD-001",
  "customer_name": "Juan Dela Cruz",
  "print_type": "Black and White",
  "num_pages": 50,
  "price_per_page": 2.0,
  "total_cost": 100.0,
  "status": "Pending",
  "notes": "Urgent order",
  "created_at": "2026-03-06T10:30:00",
  "updated_at": "2026-03-06T10:30:00"
}
```

#### 2️⃣ View All Orders

```bash
curl -X GET "http://localhost:8000/orders"
```

#### 3️⃣ Get Specific Order by ID

```bash
curl -X GET "http://localhost:8000/orders/{order_id}"
```

#### 4️⃣ Get Order by Order Number

```bash
curl -X GET "http://localhost:8000/orders/number/ORD-001"
```

#### 5️⃣ Update Order Status

```bash
curl -X PATCH "http://localhost:8000/orders/{order_id}" ^
  -H "Content-Type: application/json" ^
  -d "{\"status\":\"Completed\"}"
```

#### 6️⃣ Get Income Summary

```bash
curl -X GET "http://localhost:8000/income/summary"
```

#### 7️⃣ Get Income Summary for Date Range

```bash
curl -X GET "http://localhost:8000/income/summary?start_date=2026-03-01&end_date=2026-03-06"
```

#### 8️⃣ View Pricing Information

```bash
curl -X GET "http://localhost:8000/pricing"
```

### Method 3: Using Python Requests

Create a file `test_api.py`:

```python
import requests

BASE_URL = "http://localhost:8000"

# Create an order
order_data = {
    "customer_name": "Maria Santos",
    "print_type": "Colored",
    "num_pages": 25,
    "notes": "Print in high quality"
}

response = requests.post(f"{BASE_URL}/orders", json=order_data)
print("Order created:", response.json())

# Get all orders
response = requests.get(f"{BASE_URL}/orders")
print("All orders:", response.json())

# Get income summary
response = requests.get(f"{BASE_URL}/income/summary")
print("Income summary:", response.json())
```

Run it:
```bash
python test_api.py
```

---

## 🎯 How to Accept Pending Orders

### ⭐ NEW! Dedicated Endpoints (Easiest Way)

**1. View pending orders:**
```bash
curl -X GET "http://localhost:8000/orders?status=Pending"
```

**2. Accept an order (just one simple call!):**
```bash
curl -X POST "http://localhost:8000/orders/1/accept"
```

**3. Complete the order when printing is done:**
```bash
curl -X POST "http://localhost:8000/orders/1/complete"
```

**4. Cancel an order if needed:**
```bash
curl -X POST "http://localhost:8000/orders/1/cancel?reason=Customer%20changed%20mind"
```

### 🌐 Using the Browser (Interactive Docs):

1. Go to: **http://localhost:8000/docs**
2. Find **`POST /orders/{order_id}/accept`**
3. Click "Try it out" → Enter order ID (e.g., `1`) → Click "Execute"
4. Done! Order is now Processing! ✅

### Order Workflow:

```
Pending → [/accept] → Processing → [/complete] → Completed
   ↓                       ↓
[/cancel]           [/cancel]
   ↓                       ↓
Cancelled             Cancelled
```

**📖 For detailed instructions with multiple methods, see [HOW_TO_ACCEPT_ORDERS.md](HOW_TO_ACCEPT_ORDERS.md)**

---

## 📊 API Endpoints Reference

### Orders Management

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| `POST` | `/orders` | Create new order | Cashier |
| `GET` | `/orders` | View all orders | All |
| `GET` | `/orders/{order_id}` | Get order by ID | All |
| `GET` | `/orders/number/{order_number}` | Get order by number | All |
| **`POST`** | **`/orders/{order_id}/accept`** | **✨ Accept pending order** | **Cashier** |
| **`POST`** | **`/orders/{order_id}/complete`** | **✨ Complete processing order** | **Cashier** |
| **`POST`** | **`/orders/{order_id}/cancel`** | **✨ Cancel an order** | **Cashier** |
| `PATCH` | `/orders/{order_id}` | Update order status/notes | Cashier |
| `DELETE` | `/orders/{order_id}` | Delete order | Owner |

### Reports

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| `GET` | `/income/summary` | Get income summary | Owner |
| `GET` | `/pricing` | View pricing information | All |

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Welcome message |
| `GET` | `/health` | Health check |

---

## 💡 Example Workflow

### Typical Daily Operations:

1. **Cashier receives customer request:**
   - Customer: "I need 100 pages in Black and White"
   - Cashier creates order via API
   - System calculates: 100 × ₱2.00 = ₱200.00

2. **Process the order:**
   - Update status to "Processing"
   - Print the documents
   - Update status to "Completed"

3. **Owner monitors business:**
   - Check income summary
   - View total orders for the day
   - Track completed vs pending orders

---

## 🔧 Project Structure

```
c:\Printing_Management\
│
├── main.py                 # Main FastAPI application
├── schemas.py              # Data models and schemas
├── requirements.txt        # Python dependencies
├── Printing Shop.txt       # Product Requirements Document
└── README.md              # This file
```

---

## 📝 Data Models

### Order Schema
```python
{
  "customer_name": "Juan Dela Cruz",      # Customer name
  "print_type": "Black and White",        # Print quality type
  "num_pages": 50,                        # Number of pages
  "notes": "Optional notes"               # Additional instructions
}
```

### Order Response
```python
{
  "id": "1",                              # Simple order ID
  "order_number": "ORD-001",              # Readable order number
  "customer_name": "Juan Dela Cruz",
  "print_type": "Black and White",
  "num_pages": 50,
  "price_per_page": 2.0,                 # Auto-calculated
  "total_cost": 100.0,                   # Auto-calculated
  "status": "Pending",                   # Current status
  "notes": "Optional notes",
  "created_at": "2026-03-06T10:30:00",
  "updated_at": "2026-03-06T10:30:00"
}
```

---

## ⚙️ Configuration

### Pricing (Defined in main.py)

You can modify prices by editing the `PRICES` dictionary:

```python
PRICES = {
    PrintType.BLACK_AND_WHITE: 2.00,   # PHP per page
    PrintType.COLORED: 5.00,           # PHP per page
    PrintType.PHOTO_PAPER: 20.00       # PHP per page
}
```

### Server Configuration

Default settings:
- Host: `0.0.0.0` (accessible from network)
- Port: `8000`
- CORS: Enabled for all origins

To change the port, modify the last line in `main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8000)  # Change port here
```

---

## 🔍 Troubleshooting

### Issue: "Module not found" error
**Solution:** Make sure you installed dependencies:
```bash
pip install -r requirements.txt
```

### Issue: "Port already in use"
**Solution:** Either:
1. Stop the other application using port 8000, or
2. Change the port in `main.py` (see Configuration section)

### Issue: "Python not found"
**Solution:** Install Python 3.8+ from https://www.python.org/downloads/

### Issue: Orders disappear after restart
**Expected behavior:** The system uses in-memory storage (no database) as specified in the PRD. All data is temporary and will be lost when the server stops.

---

## 🎯 Requirements Checklist

Based on the PRD (Printing Shop.txt):

- ✅ Automates printing system processes
- ✅ Uses FastAPI framework
- ✅ Temporarily stores data without database (in-memory)
- ✅ Accepts and records printing orders
- ✅ Eliminates manual recording errors
- ✅ Automatically computes total costs
- ✅ Calculates costs by print type (BW: ₱2, Colored: ₱5, Photo: ₱20)
- ✅ Allows viewing existing orders
- ✅ Retrieves specific order information
- ✅ Prevents order duplication (unique order numbers)
- ✅ Supports Owner, Cashier, and Client roles
- ✅ Provides income summaries for monitoring

---

## 📞 Support

For issues or questions:
1. Check the interactive documentation at http://localhost:8000/docs
2. Review the PRD document: `Printing Shop.txt`
3. Verify all prerequisites are installed

---

## 📄 License

This is a conceptual prototype for educational purposes.

---

## 🚀 Next Steps (Future Enhancements)

While this version meets all PRD requirements for conceptualization, consider:
- Adding persistent database (SQLite, PostgreSQL)
- User authentication and authorization
- Web frontend interface
- PDF generation for receipts
- Email notifications
- Payment tracking
- Inventory management

---

**Made with ❤️ for Printzy Printing Shop**
