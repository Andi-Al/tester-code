# Testing Framework Documentation

## Cara Kerja Sistem Testing

Sistem testing ini menggunakan **pytest** sebagai framework utama dengan pendekatan comprehensive testing yang mencakup berbagai jenis pengujian.

### Arsitektur Sistem

```
/workspace/
├── app.py                 # Aplikasi utama yang diuji
├── tests/
│   └── test_app.py        # Suite pengujian lengkap
├── requirements.txt       # Dependencies
├── pytest.ini            # Konfigurasi pytest
└── TESTING_GUIDE.md      # Dokumentasi ini
```

### Komponen Utama

#### 1. **Application Module (app.py)**
Berisi kode aplikasi yang akan diuji:
- `UserService`: Class untuk operasi user dengan HTTP requests
- `calculate_total()`: Fungsi kalkulasi total
- `apply_discount()`: Fungsi penerapan diskon
- `validate_email()`: Fungsi validasi email
- `process_order()`: Fungsi pemrosesan order

#### 2. **Test Suite (tests/test_app.py)**
Berisi berbagai jenis pengujian:

##### A. Unit Tests
Menguji fungsi individual secara terisolasi:
```python
class TestCalculateTotal:
    def test_empty_list(self):
        assert calculate_total([]) == 0.0
    
    def test_multiple_items(self):
        assert calculate_total([10.0, 20.0, 30.0]) == 60.0
```

##### B. Parameterized Tests
Menjalankan test yang sama dengan data berbeda:
```python
@pytest.mark.parametrize("items,expected", [
    ([1, 2, 3], 6),
    ([0.5, 0.5], 1.0),
])
def test_parameterized(self, items, expected):
    assert calculate_total(items) == expected
```

##### C. Mocking Tests
Mengisolasi external dependencies (API calls):
```python
@patch('app.requests.get')
def test_get_user_success(self, mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_get.return_value = mock_response
    
    service = UserService()
    result = service.get_user(1)
    assert result is not None
```

##### D. Exception Testing
Menguji handling error:
```python
def test_invalid_negative_discount(self):
    with pytest.raises(ValueError, match="Discount must be between 0 and 100"):
        apply_discount(100.0, -10)
```

##### E. Integration Tests
Menguji alur kerja end-to-end:
```python
def test_complete_order_flow(self):
    items = [fake.pyfloat(min_value=1, max_value=100) for _ in range(3)]
    order_data = {
        'items': items,
        'customer_id': fake.random_int(min=1, max=1000),
        'shipping_address': fake.address()
    }
    result = process_order(order_data)
    assert result['status'] == 'confirmed'
```

##### F. Fixture-based Tests
Menggunakan reusable test data:
```python
@pytest.fixture
def sample_order():
    return {
        'items': [10.0, 20.0, 30.0],
        'customer_id': 123,
        'shipping_address': '123 Test St'
    }

def test_order_with_fixture(self, sample_order):
    result = process_order(sample_order)
    assert result['status'] == 'confirmed'
```

### Cara Menjalankan Tests

#### Instalasi Dependencies
```bash
pip install -r requirements.txt
```

#### Jalankan Semua Tests
```bash
pytest
```

#### Jalankan dengan Verbose Output
```bash
pytest -v
```

#### Jalankan Test Tertentu
```bash
# Berdasarkan nama file
pytest tests/test_app.py

# Berdasarkan class
pytest tests/test_app.py::TestCalculateTotal

# Berdasarkan fungsi
pytest tests/test_app.py::TestCalculateTotal::test_empty_list

# Dengan keyword
pytest -k "test_valid"
```

#### Jalankan dengan Coverage Report
```bash
pytest --cov=app --cov-report=html
# Buka htmlcov/index.html di browser
```

#### Jalankan Specific Markers
```bash
# Hanya unit tests
pytest -m unit

# Kecuali slow tests
pytest -m "not slow"
```

## Best Practices Testing

### 1. **Prinsip FIRST**
- **F**ast: Tests harus cepat dieksekusi
- **I**ndependent: Tests tidak boleh saling bergantung
- **R**epeatable: Hasil konsisten di berbagai environment
- **S**elf-validating: Pass/fail jelas tanpa interpretasi manual
- **T**imely: Ditulis sebelum atau bersamaan dengan kode production

### 2. **Struktur Test yang Baik**
Gunakan pola **Arrange-Act-Assert (AAA)**:
```python
def test_example():
    # Arrange - Setup data
    items = [10.0, 20.0, 30.0]
    
    # Act - Execute code being tested
    result = calculate_total(items)
    
    # Assert - Verify results
    assert result == 60.0
```

### 3. **Naming Conventions**
- File: `test_<module>.py`
- Class: `Test<ClassName>`
- Function: `test_<scenario>_<expected_behavior>`
```python
def test_empty_list_returns_zero():
def test_invalid_email_returns_false():
def test_network_error_returns_none():
```

### 4. **Test Coverage**
Targetkan coverage minimal:
- **80%+** untuk critical business logic
- **90%+** untuk safety-critical systems
- Fokus pada **branch coverage**, bukan hanya line coverage

### 5. **Mocking Best Practices**
- Mock external dependencies (API, database, filesystem)
- Jangan mock code yang sedang diuji
- Gunakan `patch` decorator untuk scope yang jelas
- Verify mock calls dengan assertions:
```python
mock_get.assert_called_once_with('https://api.example.com/users/1')
```

### 6. **Edge Cases Testing**
Selalu test:
- Empty inputs (`[]`, `{}`, `""`)
- Boundary values (min, max, off-by-one)
- Null/None values
- Invalid formats
- Large datasets
- Concurrent access (jika applicable)

### 7. **Data-Driven Testing**
Gunakan parameterized tests untuk efisiensi:
```python
@pytest.mark.parametrize("input,expected", [
    (0, 0),
    (1, 1),
    (10, 55),
    (100, 5050),
])
def test_sum_formula(self, input, expected):
    assert sum(range(input + 1)) == expected
```

### 8. **Fixtures untuk Reusability**
Buat fixtures untuk setup yang kompleks:
```python
@pytest.fixture
def authenticated_client():
    client = TestClient(app)
    token = get_auth_token()
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client

def test_protected_endpoint(authenticated_client):
    response = authenticated_client.get("/protected")
    assert response.status_code == 200
```

### 9. **Test Isolation**
- Setiap test harus independent
- Gunakan fresh data untuk setiap test
- Cleanup setelah test selesai
- Jangan share state antar tests

### 10. **Continuous Integration**
Integrasikan dengan CI/CD pipeline:
```yaml
# Contoh GitHub Actions
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
      - run: pip install -r requirements.txt
      - run: pytest --cov=app --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v1
```

### 11. **Documentation**
- Document test purpose dalam docstring
- Gunakan descriptive test names
- Comment complex test scenarios
- Maintain README dengan contoh usage

### 12. **Performance Considerations**
- Mark slow tests dengan decorator `@pytest.mark.slow`
- Parallelize tests dengan `pytest-xdist`
- Use test databases (in-memory SQLite)
- Mock time-consuming operations

## Metrics & Monitoring

Track metrics berikut:
- **Code Coverage**: Persentase kode yang di-test
- **Test Pass Rate**: Persentase tests yang pass
- **Execution Time**: Waktu eksekusi total
- **Flaky Tests**: Tests yang inconsistent
- **Defect Detection Rate**: Bugs ditemukan oleh tests vs production

## Common Pitfalls to Avoid

❌ **Jangan:**
- Test implementation details
- Write tests that depend on each other
- Ignore failing tests
- Test without assertions
- Mock everything
- Write overly complex tests

✅ **Lakukan:**
- Test behavior, not implementation
- Keep tests simple and readable
- Fix failing tests immediately
- Each test should have clear assertions
- Mock only external dependencies
- Refactor tests like production code

## Kesimpulan

Sistem testing ini memberikan foundation yang solid untuk:
1. **Mencegah regressions** saat refactoring
2. **Dokumentasi hidup** dari bagaimana code seharusnya bekerja
3. **Confidence** untuk deploy changes
4. **Early bug detection** dalam development cycle

Investasi dalam testing yang baik akan menghemat waktu dan effort dalam long term maintenance.
