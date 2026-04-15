"""
Test suite for the application module.
This demonstrates comprehensive testing practices including:
- Unit tests
- Integration tests
- Mocking external dependencies
- Parameterized tests
- Edge case testing
- Exception testing
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from faker import Faker
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import (
    UserService,
    calculate_total,
    apply_discount,
    validate_email,
    process_order
)

# Initialize Faker for generating test data
fake = Faker()


class TestCalculateTotal:
    """Test suite for calculate_total function."""
    
    def test_empty_list(self):
        """Test with empty list should return 0.0."""
        assert calculate_total([]) == 0.0
    
    def test_single_item(self):
        """Test with single item."""
        assert calculate_total([10.5]) == 10.5
    
    def test_multiple_items(self):
        """Test with multiple items."""
        items = [10.0, 20.0, 30.0]
        assert calculate_total(items) == 60.0
    
    def test_negative_values(self):
        """Test with negative values (refunds)."""
        items = [100.0, -20.0, 50.0]
        assert calculate_total(items) == 130.0
    
    def test_float_precision(self):
        """Test with floating point numbers."""
        items = [10.99, 5.49, 3.52]
        assert abs(calculate_total(items) - 20.0) < 0.01
    
    @pytest.mark.parametrize("items,expected", [
        ([1, 2, 3], 6),
        ([0.5, 0.5], 1.0),
        ([100], 100),
        ([-10, -20], -30),
    ])
    def test_parameterized(self, items, expected):
        """Parameterized test for various scenarios."""
        assert calculate_total(items) == expected


class TestApplyDiscount:
    """Test suite for apply_discount function."""
    
    def test_zero_discount(self):
        """Test with 0% discount."""
        assert apply_discount(100.0, 0) == 100.0
    
    def test_full_discount(self):
        """Test with 100% discount."""
        assert apply_discount(100.0, 100) == 0.0
    
    def test_partial_discount(self):
        """Test with 50% discount."""
        assert apply_discount(100.0, 50) == 50.0
    
    def test_decimal_discount(self):
        """Test with decimal discount percentage."""
        assert abs(apply_discount(100.0, 15.5) - 84.5) < 0.01
    
    def test_invalid_negative_discount(self):
        """Test that negative discount raises ValueError."""
        with pytest.raises(ValueError, match="Discount must be between 0 and 100"):
            apply_discount(100.0, -10)
    
    def test_invalid_excessive_discount(self):
        """Test that discount > 100 raises ValueError."""
        with pytest.raises(ValueError, match="Discount must be between 0 and 100"):
            apply_discount(100.0, 150)


class TestValidateEmail:
    """Test suite for validate_email function."""
    
    def test_valid_email_simple(self):
        """Test valid simple email."""
        assert validate_email("user@example.com") is True
    
    def test_valid_email_with_subdomain(self):
        """Test valid email with subdomain."""
        assert validate_email("user@mail.example.com") is True
    
    def test_valid_email_with_plus(self):
        """Test valid email with plus sign."""
        assert validate_email("user+tag@example.com") is True
    
    def test_valid_email_generated(self):
        """Test valid generated email."""
        email = fake.email()
        assert validate_email(email) is True
    
    @pytest.mark.parametrize("invalid_email", [
        "invalid",
        "@example.com",
        "user@",
        "user@.com",
        "user@example",
        "user name@example.com",
        "",
        "user@@example.com",
    ])
    def test_invalid_emails(self, invalid_email):
        """Test various invalid email formats."""
        assert validate_email(invalid_email) is False


class TestProcessOrder:
    """Test suite for process_order function."""
    
    def test_valid_order(self):
        """Test processing a valid order."""
        order_data = {
            'items': [10.0, 20.0, 30.0],
            'customer_id': 123,
            'shipping_address': '123 Main St'
        }
        result = process_order(order_data)
        
        assert result['status'] == 'confirmed'
        assert result['order_id'] == 'ORD-12345'
        assert result['subtotal'] == 60.0
        assert result['tax'] == 6.0
        assert result['total'] == 66.0
    
    def test_missing_items_field(self):
        """Test order without items field."""
        order_data = {
            'customer_id': 123,
            'shipping_address': '123 Main St'
        }
        with pytest.raises(ValueError, match="Missing required field: items"):
            process_order(order_data)
    
    def test_missing_customer_id(self):
        """Test order without customer_id field."""
        order_data = {
            'items': [10.0],
            'shipping_address': '123 Main St'
        }
        with pytest.raises(ValueError, match="Missing required field: customer_id"):
            process_order(order_data)
    
    def test_empty_items_list(self):
        """Test order with empty items list."""
        order_data = {
            'items': [],
            'customer_id': 123,
            'shipping_address': '123 Main St'
        }
        with pytest.raises(ValueError, match="Order must contain at least one item"):
            process_order(order_data)
    
    def test_order_with_many_items(self):
        """Test order with many items."""
        items = [float(i) for i in range(1, 11)]  # 1.0 to 10.0
        order_data = {
            'items': items,
            'customer_id': 456,
            'shipping_address': fake.address()
        }
        result = process_order(order_data)
        
        expected_subtotal = sum(items)
        assert result['subtotal'] == expected_subtotal
        assert abs(result['tax'] - expected_subtotal * 0.1) < 0.01
        assert abs(result['total'] - (expected_subtotal * 1.1)) < 0.01


class TestUserService:
    """Test suite for UserService class with mocking."""
    
    @patch('app.requests.get')
    def test_get_user_success(self, mock_get):
        """Test successful user retrieval."""
        # Setup mock
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'id': 1,
            'name': 'John Doe',
            'email': 'john@example.com'
        }
        mock_get.return_value = mock_response
        
        # Execute
        service = UserService()
        result = service.get_user(1)
        
        # Assert
        assert result is not None
        assert result['id'] == 1
        assert result['name'] == 'John Doe'
        mock_get.assert_called_once_with('https://api.example.com/users/1')
    
    @patch('app.requests.get')
    def test_get_user_not_found(self, mock_get):
        """Test user not found (404)."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        service = UserService()
        result = service.get_user(999)
        
        assert result is None
    
    @patch('app.requests.get')
    def test_get_user_network_error(self, mock_get):
        """Test network error handling."""
        mock_get.side_effect = Exception("Network error")
        
        service = UserService()
        result = service.get_user(1)
        
        assert result is None
    
    @patch('app.requests.post')
    def test_create_user_success(self, mock_post):
        """Test successful user creation."""
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {
            'id': 2,
            'name': 'Jane Doe',
            'email': 'jane@example.com'
        }
        mock_post.return_value = mock_response
        
        service = UserService()
        result = service.create_user('Jane Doe', 'jane@example.com')
        
        assert result is not None
        assert result['id'] == 2
        mock_post.assert_called_once()
    
    @patch('app.requests.delete')
    def test_delete_user_success(self, mock_delete):
        """Test successful user deletion."""
        mock_response = Mock()
        mock_response.status_code = 204
        mock_delete.return_value = mock_response
        
        service = UserService()
        result = service.delete_user(1)
        
        assert result is True
        mock_delete.assert_called_once_with('https://api.example.com/users/1')
    
    @patch('app.requests.delete')
    def test_delete_user_failure(self, mock_delete):
        """Test failed user deletion."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_delete.return_value = mock_response
        
        service = UserService()
        result = service.delete_user(1)
        
        assert result is False
    
    def test_custom_base_url(self):
        """Test UserService with custom base URL."""
        custom_url = "https://custom-api.example.com"
        service = UserService(base_url=custom_url)
        
        assert service.base_url == custom_url


class TestIntegration:
    """Integration tests demonstrating end-to-end scenarios."""
    
    def test_complete_order_flow(self):
        """Test complete order processing flow."""
        # Generate test data
        items = [fake.pyfloat(min_value=1, max_value=100) for _ in range(3)]
        customer_id = fake.random_int(min=1, max=1000)
        address = fake.address()
        
        order_data = {
            'items': items,
            'customer_id': customer_id,
            'shipping_address': address
        }
        
        # Process order
        result = process_order(order_data)
        
        # Validate results
        assert result['status'] == 'confirmed'
        assert 'order_id' in result
        assert result['subtotal'] > 0
        assert result['tax'] > 0
        assert result['total'] > result['subtotal']
        
        # Verify calculation accuracy
        expected_subtotal = sum(items)
        assert abs(result['subtotal'] - expected_subtotal) < 0.01
    
    def test_bulk_email_validation(self):
        """Test bulk email validation."""
        valid_emails = [fake.email() for _ in range(10)]
        invalid_emails = ["invalid"] * 5
        
        for email in valid_emails:
            assert validate_email(email) is True
        
        for email in invalid_emails:
            assert validate_email(email) is False


@pytest.fixture
def sample_order():
    """Fixture providing sample order data."""
    return {
        'items': [10.0, 20.0, 30.0],
        'customer_id': 123,
        'shipping_address': '123 Test St'
    }


@pytest.fixture
def user_service():
    """Fixture providing UserService instance."""
    return UserService()


class TestWithFixtures:
    """Test suite demonstrating fixture usage."""
    
    def test_order_processing_with_fixture(self, sample_order):
        """Test order processing using fixture."""
        result = process_order(sample_order)
        assert result['status'] == 'confirmed'
        assert result['total'] == 66.0
    
    def test_service_initialization(self, user_service):
        """Test service initialization using fixture."""
        assert user_service.base_url == "https://api.example.com"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
