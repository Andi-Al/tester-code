"""
Sample application module for demonstration purposes.
This module contains functions that will be tested.
"""

import requests
from typing import Dict, Optional, List


class UserService:
    """Service for managing user operations."""
    
    def __init__(self, base_url: str = "https://api.example.com"):
        self.base_url = base_url
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Fetch user data by ID."""
        try:
            response = requests.get(f"{self.base_url}/users/{user_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception:
            return None
    
    def create_user(self, name: str, email: str) -> Optional[Dict]:
        """Create a new user."""
        try:
            payload = {"name": name, "email": email}
            response = requests.post(f"{self.base_url}/users", json=payload)
            if response.status_code == 201:
                return response.json()
            return None
        except Exception:
            return None
    
    def delete_user(self, user_id: int) -> bool:
        """Delete a user by ID."""
        try:
            response = requests.delete(f"{self.base_url}/users/{user_id}")
            return response.status_code == 204
        except Exception:
            return False


def calculate_total(items: List[float]) -> float:
    """Calculate total from list of item prices."""
    if not items:
        return 0.0
    return sum(items)


def apply_discount(total: float, discount_percent: float) -> float:
    """Apply discount to total amount."""
    if discount_percent < 0 or discount_percent > 100:
        raise ValueError("Discount must be between 0 and 100")
    return total * (1 - discount_percent / 100)


def validate_email(email: str) -> bool:
    """Validate email format."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def process_order(order_data: Dict) -> Dict:
    """Process an order and return confirmation."""
    required_fields = ['items', 'customer_id', 'shipping_address']
    
    for field in required_fields:
        if field not in order_data:
            raise ValueError(f"Missing required field: {field}")
    
    if not order_data['items']:
        raise ValueError("Order must contain at least one item")
    
    subtotal = calculate_total(order_data['items'])
    tax = subtotal * 0.1
    total = subtotal + tax
    
    return {
        'status': 'confirmed',
        'order_id': 'ORD-12345',
        'subtotal': subtotal,
        'tax': tax,
        'total': total
    }
