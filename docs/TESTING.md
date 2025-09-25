# Testing Guide

Comprehensive testing suite for the Conversation Vector Database project.

## 🧪 Test Structure

```
tests/
├── conftest.py                    # Pytest configuration and fixtures
├── test_connections.py            # Connection and integration tests
├── unit/                          # Unit tests
│   ├── test_config.py            # Configuration module tests
│   ├── test_conversation_processor.py  # Conversation processing tests
│   └── test_schema.py            # Schema validation tests
├── integration/                   # Integration tests
│   └── test_database_operations.py  # End-to-end database tests
└── fixtures/                      # Test data and utilities
    └── test_data.py              # Sample data and mock objects
```

## 🚀 Quick Start

### Install Test Dependencies
```bash
pip install -r requirements.txt
```

### Run All Tests
```bash
python run_tests.py --type all
```

### Run Specific Test Types
```bash
# Unit tests only
python run_tests.py --type unit

# Integration tests only
python run_tests.py --type integration

# Connection tests only
python run_tests.py --type connection

# Fast tests (excludes slow/performance tests)
python run_tests.py --type fast
```

## 📊 Test Categories

### Unit Tests
- **Configuration**: Environment variable loading and validation
- **Schema**: Data structure validation and metadata handling
- **Conversation Processing**: JSON parsing and text extraction
- **Individual Components**: Each module tested in isolation

### Integration Tests
- **End-to-End Pipeline**: Complete ingestion workflow
- **Database Operations**: Vector storage and retrieval
- **API Integration**: Azure OpenAI and Pinecone interactions
- **Error Handling**: Graceful failure scenarios

### Connection Tests
- **Service Authentication**: API key validation
- **Network Connectivity**: Service availability checks
- **Rate Limit Handling**: API quota management
- **Error Recovery**: Connection failure scenarios

## 🎯 Test Execution Options

### Using the Test Runner Script

```bash
# Validate test environment
python run_tests.py --type validate

# Run tests with coverage
python run_tests.py --type coverage

# Run performance tests
python run_tests.py --type performance

# Run mocked tests only
python run_tests.py --type mock

# Run specific test file
python run_tests.py --file tests/unit/test_config.py

# Run with custom markers
python run_tests.py --markers "unit and not slow"
```

### Using Pytest Directly

```bash
# All tests
pytest

# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Exclude slow tests
pytest -m "not slow"

# Specific test file
pytest tests/test_connections.py

# Verbose output with coverage
pytest -v --cov=src --cov-report=html
```

## 📋 Test Markers

Tests are organized using pytest markers:

- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.connection` - Connection-specific tests
- `@pytest.mark.mock` - Tests using mocked services
- `@pytest.mark.slow` - Tests that take longer to run
- `@pytest.mark.performance` - Performance benchmarks

### Combining Markers
```bash
# Fast unit tests only
pytest -m "unit and not slow"

# All tests except integration
pytest -m "not integration"

# Connection tests that use mocks
pytest -m "connection and mock"
```

## 🔧 Test Configuration

### Environment Setup

Tests automatically configure a test environment:

```python
# Automatic environment variables for testing
TESTING=true
AZURE_OPENAI_API_KEY=test_key
AZURE_OPENAI_ENDPOINT=https://test.openai.azure.com/
PINECONE_API_KEY=test_pinecone_key
```

### Mock vs Real API Tests

**Mocked Tests** (Default):
- Use `@pytest.mark.mock`
- Mock API responses for fast, reliable testing
- No real API calls or costs
- Always available

**Real API Tests**:
- Require actual API credentials
- Test real service integration
- Use `@pytest.mark.skip` if credentials unavailable
- Useful for validation

### Configuration Detection

Tests automatically detect available configuration:

```bash
# Check what tests will run
python run_tests.py --check-config

# Output example:
✅ Real API credentials configured - integration tests will run
⚠️  API credentials not configured - integration tests will be mocked
```

## 🎨 Writing New Tests

### Unit Test Example

```python
import pytest
from src.config import Config

class TestConfig:
    def test_config_validation_success(self):
        """Test successful configuration validation."""
        with patch.dict(os.environ, {
            'AZURE_OPENAI_API_KEY': 'test_key',
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'PINECONE_API_KEY': 'test_pinecone_key'
        }):
            config = Config()
            assert config.validate() is True

    @pytest.mark.unit
    def test_missing_fields(self):
        """Test handling of missing configuration fields."""
        config = Config()
        missing = config.get_missing_fields()
        assert isinstance(missing, list)
```

### Integration Test Example

```python
@pytest.mark.integration
class TestDatabaseIntegration:
    def test_complete_pipeline(self, ingestion_pipeline, sample_conversations):
        """Test complete ingestion pipeline."""
        # Setup
        assert ingestion_pipeline.setup_index()

        # Process conversation
        vector_ids = ingestion_pipeline.process_single_conversation(
            sample_conversations["standard"]
        )

        assert vector_ids is not None
        assert len(vector_ids) > 0

        # Test search
        results = ingestion_pipeline.search_conversations("login issues")
        assert len(results) > 0
```

### Using Fixtures

```python
def test_with_sample_data(sample_conversations, mock_embeddings):
    """Test using provided fixtures."""
    conversation = sample_conversations["standard"]
    embedding = mock_embeddings["login_issue"]

    assert conversation["id"] == "conv_standard_001"
    assert len(embedding) == 1536
```

## 📈 Coverage Reports

### Generate Coverage Report
```bash
python run_tests.py --type coverage
```

### View HTML Report
```bash
# Generated at htmlcov/index.html
open htmlcov/index.html
```

### Coverage Goals
- **Overall**: 80% minimum
- **Core modules**: 90% target
- **Critical paths**: 100% required

## 🐛 Debugging Tests

### Verbose Output
```bash
pytest -v -s  # Show print statements
```

### Debug Specific Test
```bash
pytest tests/unit/test_config.py::TestConfig::test_config_validation -v -s
```

### Debug with PDB
```python
def test_debug_example():
    import pdb; pdb.set_trace()  # Breakpoint
    # Test code here
```

### Log Test Output
```bash
pytest --log-cli-level=DEBUG
```

## ⚡ Performance Testing

### Run Performance Tests
```bash
python run_tests.py --type performance
```

### Performance Benchmarks
- **Batch Processing**: <30 seconds for 50 conversations
- **Search Response**: <2 seconds per query
- **Index Creation**: <10 seconds
- **Memory Usage**: <500MB during testing

### Custom Performance Test
```python
@pytest.mark.performance
def test_large_batch_performance():
    """Test performance with large data sets."""
    import time

    start_time = time.time()
    # ... test code ...
    end_time = time.time()

    assert (end_time - start_time) < 30  # Must complete in 30 seconds
```

## 🔄 Continuous Integration

### Test Automation
```yaml
# Example GitHub Actions
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python run_tests.py --type coverage
```

### Pre-commit Hooks
```bash
# Run fast tests before commits
python run_tests.py --type fast
```

## 📚 Test Data Management

### Sample Data
- Located in `tests/fixtures/test_data.py`
- Multiple conversation formats
- Expected analysis results
- Mock embedding vectors

### Creating Test Data
```python
from tests.fixtures.test_data import get_sample_conversation

def test_with_custom_data():
    conversation = get_sample_conversation("standard_format")
    # Use in test...
```

### Test File Generation
```python
def test_with_temp_file(temp_test_file):
    """Use temporary test file fixture."""
    test_data = {"messages": [{"speaker": "user", "content": "test"}]}
    file_path = temp_test_file(test_data)

    # Use file_path in test...
```

## 🚨 Troubleshooting

### Common Issues

#### "Import Error: No module named 'src'"
```bash
# Ensure PYTHONPATH includes project root
export PYTHONPATH=.
pytest
```

#### "Fixture not found"
```bash
# Check conftest.py is in tests directory
ls tests/conftest.py
```

#### "Tests running slow"
```bash
# Run only fast tests
python run_tests.py --type fast
```

#### "Mock not working"
```bash
# Check import paths match exactly
# Use pytest -s to see mock calls
pytest -s tests/test_connections.py::TestAzureOpenAIConnection::test_generate_embeddings_success
```

### Test Environment Issues

#### Missing Dependencies
```bash
pip install -r requirements.txt
```

#### Configuration Errors
```bash
python run_tests.py --check-config
```

#### Permission Issues
```bash
chmod +x run_tests.py
```

## 📖 Best Practices

### Test Organization
- One test class per module being tested
- Clear, descriptive test names
- Group related tests together
- Use fixtures for common setup

### Test Quality
- Test one thing per test method
- Use meaningful assertions
- Include positive and negative test cases
- Test edge cases and error conditions

### Mock Usage
- Mock external dependencies
- Use realistic mock data
- Verify mock interactions when important
- Don't over-mock (test real logic)

### Performance
- Use fast mocks for regular tests
- Save real API tests for integration
- Mark slow tests appropriately
- Monitor test execution time

## 🎯 Next Steps

1. **Run Initial Tests**: `python run_tests.py --type all`
2. **Check Coverage**: `python run_tests.py --type coverage`
3. **Add Custom Tests**: Follow examples above
4. **Set up CI/CD**: Use provided GitHub Actions template
5. **Monitor Performance**: Regular performance test runs

The testing suite provides comprehensive coverage while being fast and reliable for development workflows.