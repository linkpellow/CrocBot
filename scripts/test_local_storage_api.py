#!/usr/bin/env python3
"""
Test script for CrokBot local storage API endpoints.
Tests the REST API functionality for local storage.
"""

import sys
import os
import requests
import json
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Test configuration
BASE_URL = "http://localhost:8000/api/v1/local-storage"
TEST_LEAD = {
    "first_name": "API",
    "last_name": "Test",
    "email": "api.test@example.com",
    "company": "API Testing Corp",
    "job_title": "API Tester"
}


def test_health_check():
    """Test the health check endpoint."""
    print("Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Health check passed: {data}")
            return True
        else:
            print(f"  ✗ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("  ✗ Could not connect to API server")
        print("  Make sure the API server is running on localhost:8000")
        return False
    except Exception as e:
        print(f"  ✗ Health check error: {e}")
        return False


def test_add_lead():
    """Test adding a lead via API."""
    print("\nTesting add lead...")
    try:
        response = requests.post(
            f"{BASE_URL}/leads",
            json=TEST_LEAD,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Lead added successfully: {data}")
            return data.get("lead_id")
        else:
            print(f"  ✗ Add lead failed: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
    except Exception as e:
        print(f"  ✗ Add lead error: {e}")
        return None


def test_get_leads():
    """Test getting leads via API."""
    print("\nTesting get leads...")
    try:
        response = requests.get(f"{BASE_URL}/leads")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Retrieved {data['total']} leads")
            return data['leads']
        else:
            print(f"  ✗ Get leads failed: {response.status_code}")
            return []
    except Exception as e:
        print(f"  ✗ Get leads error: {e}")
        return []


def test_get_lead(lead_id):
    """Test getting a specific lead via API."""
    print(f"\nTesting get lead {lead_id}...")
    try:
        response = requests.get(f"{BASE_URL}/leads/{lead_id}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Retrieved lead: {data['first_name']} {data['last_name']}")
            return data
        else:
            print(f"  ✗ Get lead failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"  ✗ Get lead error: {e}")
        return None


def test_search_leads():
    """Test searching leads via API."""
    print("\nTesting search leads...")
    try:
        response = requests.get(f"{BASE_URL}/search", params={"company": "API Testing Corp"})
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Search found {data['total']} leads")
            return data['leads']
        else:
            print(f"  ✗ Search failed: {response.status_code}")
            return []
    except Exception as e:
        print(f"  ✗ Search error: {e}")
        return []


def test_update_lead(lead_id):
    """Test updating a lead via API."""
    print(f"\nTesting update lead {lead_id}...")
    try:
        updates = {
            "enrichment_status": "completed",
            "confidence_score": 0.95
        }
        
        response = requests.put(
            f"{BASE_URL}/leads/{lead_id}",
            json=updates,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Lead updated successfully: {data}")
            return True
        else:
            print(f"  ✗ Update lead failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ✗ Update lead error: {e}")
        return False


def test_get_statistics():
    """Test getting storage statistics via API."""
    print("\nTesting get statistics...")
    try:
        response = requests.get(f"{BASE_URL}/statistics")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Retrieved statistics: {data}")
            return data
        else:
            print(f"  ✗ Get statistics failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"  ✗ Get statistics error: {e}")
        return None


def test_create_backup():
    """Test creating a backup via API."""
    print("\nTesting create backup...")
    try:
        response = requests.post(f"{BASE_URL}/backup")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Backup created successfully: {data}")
            return True
        else:
            print(f"  ✗ Create backup failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ✗ Create backup error: {e}")
        return False


def test_export_csv():
    """Test CSV export via API."""
    print("\nTesting CSV export...")
    try:
        response = requests.post(
            f"{BASE_URL}/export/csv",
            data={"file_name": "test_export.csv"}
        )
        
        if response.status_code == 200:
            print(f"  ✓ CSV export successful")
            # Save the CSV file
            with open("test_export.csv", "wb") as f:
                f.write(response.content)
            print(f"  ✓ CSV saved as test_export.csv")
            return True
        else:
            print(f"  ✗ CSV export failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ✗ CSV export error: {e}")
        return False


def main():
    """Run all API tests."""
    print("CrokBot Local Storage API Test")
    print("=" * 40)
    
    # Check if API server is running
    if not test_health_check():
        print("\nAPI server is not running. Please start the server first:")
        print("  cd /path/to/crokbot")
        print("  python3 -m uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000")
        return
    
    # Run tests
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Add lead
    total_tests += 1
    lead_id = test_add_lead()
    if lead_id:
        tests_passed += 1
    
    # Test 2: Get leads
    total_tests += 1
    leads = test_get_leads()
    if leads:
        tests_passed += 1
    
    # Test 3: Get specific lead
    if lead_id:
        total_tests += 1
        lead = test_get_lead(lead_id)
        if lead:
            tests_passed += 1
    
    # Test 4: Search leads
    total_tests += 1
    search_results = test_search_leads()
    if search_results:
        tests_passed += 1
    
    # Test 5: Update lead
    if lead_id:
        total_tests += 1
        if test_update_lead(lead_id):
            tests_passed += 1
    
    # Test 6: Get statistics
    total_tests += 1
    stats = test_get_statistics()
    if stats:
        tests_passed += 1
    
    # Test 7: Create backup
    total_tests += 1
    if test_create_backup():
        tests_passed += 1
    
    # Test 8: Export CSV
    total_tests += 1
    if test_export_csv():
        tests_passed += 1
    
    # Summary
    print("\n" + "=" * 40)
    print(f"Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Local storage API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    print(f"\nAPI Base URL: {BASE_URL}")
    print("You can view the API documentation at: http://localhost:8000/docs")


if __name__ == "__main__":
    main()
