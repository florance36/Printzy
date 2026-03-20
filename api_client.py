"""
Printzy Terminal-Based API Client
A command-line interface to interact with the Printzy FastAPI service
"""
import requests
import json
from typing import Optional, Dict, Any
from datetime import datetime
import sys


class PrintzyAPIClient:
    """Terminal-based API client for Printzy Printing Shop Management System"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the API client with base URL"""
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.is_connected = False
        
    def check_connection(self) -> bool:
        """Check if the API server is accessible"""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            self.is_connected = response.status_code == 200
            return self.is_connected
        except Exception as e:
            print(f"❌ Cannot connect to API server: {e}")
            self.is_connected = False
            return False
    
    def create_order(self, customer_name: str, print_type: str, 
                    num_pages: int, notes: Optional[str] = None) -> Dict[Any, Any]:
        """Create a new printing order"""
        try:
            payload = {
                "customer_name": customer_name,
                "print_type": print_type,
                "num_pages": num_pages,
                "notes": notes
            }
            response = self.session.post(
                f"{self.base_url}/orders",
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}
    
    def get_all_orders(self) -> Dict[Any, Any]:
        """Retrieve all orders"""
        try:
            response = self.session.get(f"{self.base_url}/orders", timeout=10)
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}
    
    def get_order(self, order_id: str) -> Dict[Any, Any]:
        """Retrieve a specific order by ID"""
        try:
            response = self.session.get(
                f"{self.base_url}/orders/{order_id}",
                timeout=10
            )
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}
    
    def update_order(self, order_id: str, status: Optional[str] = None,
                    notes: Optional[str] = None) -> Dict[Any, Any]:
        """Update an existing order"""
        try:
            payload = {}
            if status:
                payload["status"] = status
            if notes:
                payload["notes"] = notes
            
            response = self.session.patch(
                f"{self.base_url}/orders/{order_id}",
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}
    
    def get_income_summary(self) -> Dict[Any, Any]:
        """Get income summary report"""
        try:
            response = self.session.get(
                f"{self.base_url}/income/summary",
                timeout=10
            )
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}


def print_menu():
    """Display the main menu"""
    print("\n" + "="*60)
    print("  PRINTZY - Printing Shop Management System")
    print("="*60)
    print("1.   Create New Order")
    print("2.  View All Orders")
    print("3.  Search Order by ID")
    print("4.   Update Order Status")
    print("5.  View Income Summary")
    print("6.  Run Test Demo")
    print("7.  Exit")
    print("="*60)


def print_order(order: Dict[Any, Any]) -> None:
    """Pretty print an order"""
    print(f"\n{'─'*60}")
    print(f"Order ID: {order.get('id')} | Order #: {order.get('order_number')}")
    print(f"Customer: {order.get('customer_name')}")
    print(f"Print Type: {order.get('print_type')}")
    print(f"Pages: {order.get('num_pages')} | Price/page: PHP {order.get('price_per_page')}")
    print(f"Total Cost: PHP {order.get('total_cost'):.2f}")
    print(f"Status: {order.get('status')}")
    if order.get('notes'):
        print(f"Notes: {order.get('notes')}")
    print(f"Created: {order.get('created_at')}")
    print(f"{'─'*60}\n")


def create_order_interactive(client: PrintzyAPIClient) -> None:
    """Interactive order creation"""
    print("\n CREATE NEW ORDER")
    print("─"*40)
    
    customer_name = input("Enter customer name: ").strip()
    if not customer_name:
        print("❌ Customer name cannot be empty!")
        return
    
    print("\nPrint Types:")
    print("1. Black and White (PHP 2.00/page)")
    print("2. Colored (PHP 5.00/page)")
    print("3. Photo Paper (PHP 20.00/page)")
    
    type_choice = input("Select print type (1-3): ").strip()
    print_types = {
        "1": "Black and White",
        "2": "Colored",
        "3": "Photo Paper"
    }
    
    if type_choice not in print_types:
        print("❌ Invalid choice!")
        return
    
    print_type = print_types[type_choice]
    
    try:
        num_pages = int(input("Enter number of pages: ").strip())
        if num_pages <= 0:
            print("❌ Number of pages must be greater than 0!")
            return
    except ValueError:
        print("❌ Invalid number!")
        return
    
    notes = input("Enter notes (optional, press Enter to skip): ").strip()
    notes = notes if notes else None
    
    print("\n Creating order...")
    result = client.create_order(customer_name, print_type, num_pages, notes)
    
    if result["success"]:
        print("✅ Order created successfully!")
        print_order(result["data"])
    else:
        print(f"❌ Error: {result['error']}")


def view_all_orders_interactive(client: PrintzyAPIClient) -> None:
    """Interactive view all orders"""
    print("\n ALL ORDERS")
    print("─"*40)
    
    result = client.get_all_orders()
    
    if result["success"]:
        orders = result["data"]
        if not orders:
            print("No orders found.")
            return
        
        print(f"\nTotal orders: {len(orders)}\n")
        for order in orders:
            print_order(order)
    else:
        print(f" Error: {result['error']}")


def search_order_interactive(client: PrintzyAPIClient) -> None:
    """Interactive order search"""
    print("\n SEARCH ORDER")
    print("─"*40)
    
    order_id = input("Enter Order ID: ").strip()
    if not order_id:
        print(" Order ID cannot be empty!")
        return
    
    print("\n Searching...")
    result = client.get_order(order_id)
    
    if result["success"]:
        print(" Order found!")
        print_order(result["data"])
    else:
        print(f" Order not found: {result['error']}")


def update_order_interactive(client: PrintzyAPIClient) -> None:
    """Interactive order update"""
    print("\n  UPDATE ORDER")
    print("─"*40)
    
    order_id = input("Enter Order ID to update: ").strip()
    if not order_id:
        print("❌ Order ID cannot be empty!")
        return
    
    print("\nStatus Options:")
    print("1. Pending")
    print("2. Processing")
    print("3. Completed")
    print("4. Cancelled")
    
    status_choice = input("Select new status (1-4, or press Enter to skip): ").strip()
    statuses = {
        "1": "Pending",
        "2": "Processing",
        "3": "Completed",
        "4": "Cancelled"
    }
    status = statuses.get(status_choice) if status_choice else None
    
    notes = input("Enter new notes (or press Enter to skip): ").strip()
    notes = notes if notes else None
    
    if not status and not notes:
        print("❌ No updates provided!")
        return
    
    print("\n Updating order...")
    result = client.update_order(order_id, status, notes)
    
    if result["success"]:
        print("✅ Order updated successfully!")
        print_order(result["data"])
    else:
        print(f"❌ Error: {result['error']}")


def view_income_summary_interactive(client: PrintzyAPIClient) -> None:
    """Interactive income summary view"""
    print("\n INCOME SUMMARY")
    print("─"*40)
    
    result = client.get_income_summary()
    
    if result["success"]:
        summary = result["data"]
        print(f"\nTotal Orders: {summary.get('total_orders')}")
        print(f"Total Pages Printed: {summary.get('total_pages')}")
        print(f"Total Income: PHP {summary.get('total_income'):.2f}")
    else:
        print(f"❌ Error: {result['error']}")


def run_test_demo(client: PrintzyAPIClient) -> None:
    """Run a test demonstration with sample data"""
    print("\n RUNNING TEST DEMONSTRATION")
    print("="*60)
    
    # Test 1: Create multiple orders
    print("\n[Test 1] Creating 3 sample orders...")
    test_orders = [
        ("Juan Dela Cruz", "Black and White", 50, "Urgent - needed by 3 PM"),
        ("Maria Santos", "Colored", 30, "For presentation"),
        ("Pedro Reyes", "Photo Paper", 20, "Photo prints for event")
    ]
    
    created_order_ids = []
    for customer, print_type, pages, notes in test_orders:
        result = client.create_order(customer, print_type, pages, notes)
        if result["success"]:
            order_id = result["data"]["id"]
            created_order_ids.append(order_id)
            print(f"✅ Created order for {customer} (ID: {order_id})")
        else:
            print(f"❌ Failed to create order for {customer}")
    
    # Test 2: View all orders
    print("\n[Test 2] Retrieving all orders...")
    result = client.get_all_orders()
    if result["success"]:
        print(f"✅ Retrieved {len(result['data'])} orders")
    
    # Test 3: Get specific order
    if created_order_ids:
        print(f"\n[Test 3] Retrieving specific order (ID: {created_order_ids[0]})...")
        result = client.get_order(created_order_ids[0])
        if result["success"]:
            print("✅ Order details retrieved successfully")
            print_order(result["data"])
    
    # Test 4: Update order status
    if created_order_ids:
        print(f"\n[Test 4] Updating order status (ID: {created_order_ids[0]})...")
        result = client.update_order(created_order_ids[0], status="Processing")
        if result["success"]:
            print("✅ Order status updated to 'Processing'")
    
    # Test 5: View income summary
    print("\n[Test 5] Retrieving income summary...")
    result = client.get_income_summary()
    if result["success"]:
        print("✅ Income summary retrieved:")
        summary = result["data"]
        print(f"   Total Orders: {summary.get('total_orders')}")
        print(f"   Total Pages: {summary.get('total_pages')}")
        print(f"   Total Income: PHP {summary.get('total_income'):.2f}")
    
    print("\n" + "="*60)
    print("🧪 Test demonstration completed!")


def main():
    """Main application loop"""
    print("\n🚀 Starting Printzy API Client...\n")
    
    # Initialize client
    client = PrintzyAPIClient()
    
    # Check connection
    print("⏳ Connecting to API server...")
    if not client.check_connection():
        print("\n❌ Failed to connect to the API server!")
        print("   Make sure the FastAPI server is running on http://localhost:8000")
        print("\n   To start the server, run:")
        print("   python main.py")
        return
    
    print("✅ Successfully connected to Printzy API!")
    
    # Main loop
    while True:
        print_menu()
        choice = input("Enter your choice (1-7): ").strip()
        
        if choice == "1":
            create_order_interactive(client)
        elif choice == "2":
            view_all_orders_interactive(client)
        elif choice == "3":
            search_order_interactive(client)
        elif choice == "4":
            update_order_interactive(client)
        elif choice == "5":
            view_income_summary_interactive(client)
        elif choice == "6":
            run_test_demo(client)
        elif choice == "7":
            print("\n👋 Thank you for using Printzy! Goodbye!\n")
            break
        else:
            print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Program interrupted by user.")
        print("👋 Goodbye!\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        sys.exit(1)
