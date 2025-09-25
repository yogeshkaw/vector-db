#!/usr/bin/env python3
"""
Test runner script with multiple test execution options
Provides easy way to run different types of tests
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description="Running command"):
    """Run a command and handle output."""
    print(f"\n🔄 {description}")
    print(f"Command: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            if result.stdout:
                print("Output:", result.stdout)
        else:
            print(f"❌ {description} failed")
            if result.stderr:
                print("Error:", result.stderr)
            if result.stdout:
                print("Output:", result.stdout)

        return result.returncode == 0

    except Exception as e:
        print(f"❌ Failed to run command: {e}")
        return False

def run_unit_tests():
    """Run unit tests."""
    cmd = ["python", "-m", "pytest", "tests/unit/", "-m", "unit", "-v"]
    return run_command(cmd, "Running unit tests")

def run_integration_tests():
    """Run integration tests."""
    cmd = ["python", "-m", "pytest", "tests/integration/", "-m", "integration", "-v"]
    return run_command(cmd, "Running integration tests")

def run_connection_tests():
    """Run connection tests specifically."""
    cmd = ["python", "-m", "pytest", "tests/test_connections.py", "-v"]
    return run_command(cmd, "Running connection tests")

def run_all_tests():
    """Run all tests."""
    cmd = ["python", "-m", "pytest", "tests/", "-v"]
    return run_command(cmd, "Running all tests")

def run_coverage_report():
    """Run tests with coverage report."""
    cmd = ["python", "-m", "pytest", "tests/", "--cov=src", "--cov-report=html", "--cov-report=term-missing"]
    return run_command(cmd, "Running tests with coverage report")

def run_fast_tests():
    """Run fast tests (excluding slow/performance tests)."""
    cmd = ["python", "-m", "pytest", "tests/", "-m", "not slow and not performance", "-v"]
    return run_command(cmd, "Running fast tests")

def run_mock_tests():
    """Run tests that use mocked services."""
    cmd = ["python", "-m", "pytest", "tests/", "-m", "mock", "-v"]
    return run_command(cmd, "Running mocked tests")

def run_performance_tests():
    """Run performance tests."""
    cmd = ["python", "-m", "pytest", "tests/", "-m", "performance", "-v"]
    return run_command(cmd, "Running performance tests")

def validate_test_environment():
    """Validate that test environment is properly set up."""
    print("🔍 Validating test environment...")

    # Check if pytest is installed
    try:
        import pytest
        print(f"✅ pytest version: {pytest.__version__}")
    except ImportError:
        print("❌ pytest not installed. Run: pip install pytest")
        return False

    # Check if source modules can be imported
    try:
        sys.path.append(str(Path(__file__).parent))
        from src import Config, ConversationIngestionPipeline
        print("✅ Source modules can be imported")
    except ImportError as e:
        print(f"❌ Cannot import source modules: {e}")
        return False

    # Check test directory structure
    test_dirs = ["tests/unit", "tests/integration", "tests/fixtures"]
    for test_dir in test_dirs:
        if not Path(test_dir).exists():
            print(f"❌ Missing test directory: {test_dir}")
            return False
    print("✅ Test directory structure is valid")

    # Check for required test files
    required_files = [
        "tests/conftest.py",
        "tests/test_connections.py",
        "tests/unit/test_config.py",
        "tests/fixtures/test_data.py"
    ]

    for file_path in required_files:
        if not Path(file_path).exists():
            print(f"❌ Missing required test file: {file_path}")
            return False
    print("✅ All required test files present")

    return True

def check_configuration():
    """Check if configuration is set up for testing."""
    print("🔍 Checking configuration...")

    try:
        from src import Config
        config = Config()

        if config.validate():
            print("✅ Real API credentials configured - integration tests will run")
        else:
            print("⚠️  API credentials not configured - integration tests will be mocked")
            missing = config.get_missing_fields()
            print(f"   Missing: {', '.join(missing)}")

        return True

    except Exception as e:
        print(f"❌ Configuration check failed: {e}")
        return False

def show_test_summary():
    """Show available test categories and markers."""
    print("\n📋 Available Test Categories:")
    print("  • unit         - Unit tests for individual components")
    print("  • integration  - Integration tests with external services")
    print("  • connection   - Connection and authentication tests")
    print("  • mock         - Tests using mocked services")
    print("  • performance  - Performance and benchmarking tests")
    print("  • slow         - Tests that take longer to run")

    print("\n🎯 Test Markers:")
    print("  -m unit            - Run only unit tests")
    print("  -m integration     - Run only integration tests")
    print("  -m 'not slow'      - Skip slow tests")
    print("  -m 'mock'          - Run only mocked tests")
    print("  -m 'connection'    - Run only connection tests")

def main():
    parser = argparse.ArgumentParser(description="Test runner for Vector Database project")

    parser.add_argument("--type", choices=[
        "unit", "integration", "connection", "all", "coverage",
        "fast", "mock", "performance", "validate", "summary"
    ], default="all", help="Type of tests to run")

    parser.add_argument("--validate", action="store_true",
                       help="Validate test environment before running")

    parser.add_argument("--check-config", action="store_true",
                       help="Check configuration setup")

    parser.add_argument("--markers", type=str,
                       help="Custom pytest markers (e.g., 'not slow and unit')")

    parser.add_argument("--file", type=str,
                       help="Run tests from specific file")

    parser.add_argument("--verbose", action="store_true",
                       help="Verbose output")

    args = parser.parse_args()

    print("🧪 Vector Database Test Runner")
    print("=" * 40)

    # Always validate environment first
    if not validate_test_environment():
        print("\n❌ Test environment validation failed")
        sys.exit(1)

    if args.check_config or args.validate:
        if not check_configuration():
            sys.exit(1)

    if args.type == "summary":
        show_test_summary()
        return

    if args.type == "validate":
        print("\n✅ Environment validation completed successfully")
        return

    # Run specific file if provided
    if args.file:
        cmd = ["python", "-m", "pytest", args.file]
        if args.verbose:
            cmd.append("-v")
        success = run_command(cmd, f"Running tests from {args.file}")
        sys.exit(0 if success else 1)

    # Run tests with custom markers
    if args.markers:
        cmd = ["python", "-m", "pytest", "tests/", "-m", args.markers]
        if args.verbose:
            cmd.append("-v")
        success = run_command(cmd, f"Running tests with markers: {args.markers}")
        sys.exit(0 if success else 1)

    # Run tests based on type
    test_runners = {
        "unit": run_unit_tests,
        "integration": run_integration_tests,
        "connection": run_connection_tests,
        "all": run_all_tests,
        "coverage": run_coverage_report,
        "fast": run_fast_tests,
        "mock": run_mock_tests,
        "performance": run_performance_tests
    }

    runner = test_runners.get(args.type)
    if runner:
        success = runner()

        if args.type == "coverage":
            print("\n📊 Coverage report generated in htmlcov/index.html")

        if success:
            print(f"\n🎉 {args.type.capitalize()} tests completed successfully!")
        else:
            print(f"\n❌ {args.type.capitalize()} tests failed!")

        sys.exit(0 if success else 1)
    else:
        print(f"❌ Unknown test type: {args.type}")
        sys.exit(1)

if __name__ == "__main__":
    main()