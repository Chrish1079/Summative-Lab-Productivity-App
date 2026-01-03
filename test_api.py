"""
Comprehensive API testing script for authentication flow and access control.
Tests all endpoints with proper status codes and error handling.
"""
import requests
import json
import sys

BASE_URL = "http://localhost:5000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(name):
    print(f"\n{Colors.BLUE}Testing: {name}{Colors.END}")

def print_success(message):
    print(f"{Colors.GREEN}✓ {message}{Colors.END}")

def print_error(message):
    print(f"{Colors.RED}✗ {message}{Colors.END}")

def print_warning(message):
    print(f"{Colors.YELLOW}⚠ {message}{Colors.END}")

def test_health_check():
    """Test health check endpoint"""
    print_test("Health Check")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            print_success(f"Health check passed (Status: {response.status_code})")
            return True
        else:
            print_error(f"Health check failed (Status: {response.status_code})")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to server. Make sure the Flask app is running!")
        return False

def test_register():
    """Test user registration"""
    print_test("User Registration")
    
    # Test successful registration
    data = {
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "password123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/register", json=data)
        
        if response.status_code == 201:
            result = response.json()
            if 'access_token' in result and 'refresh_token' in result:
                print_success(f"Registration successful (Status: {response.status_code})")
                print(f"  User ID: {result['user']['id']}")
                return result['access_token'], result['refresh_token'], result['user']['id']
            else:
                print_error("Registration response missing tokens")
                return None, None, None
        else:
            print_error(f"Registration failed (Status: {response.status_code})")
            print(f"  Response: {response.json()}")
            return None, None, None
    except Exception as e:
        print_error(f"Registration error: {str(e)}")
        return None, None, None

def test_register_duplicate():
    """Test duplicate registration (should fail)"""
    print_test("Duplicate Registration (Should Fail)")
    
    data = {
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "password123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/register", json=data)
        
        if response.status_code == 409:
            print_success(f"Duplicate registration correctly rejected (Status: {response.status_code})")
            return True
        else:
            print_error(f"Expected 409, got {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_register_validation():
    """Test registration validation"""
    print_test("Registration Validation")
    
    # Test missing fields
    test_cases = [
        ({"username": "user"}, 400, "Missing email and password"),
        ({"email": "user@example.com"}, 400, "Missing username and password"),
        ({"password": "pass"}, 400, "Missing username and email"),
        ({"username": "u", "email": "u@example.com", "password": "123"}, 400, "Password too short"),
    ]
    
    all_passed = True
    for data, expected_status, description in test_cases:
        try:
            response = requests.post(f"{BASE_URL}/api/auth/register", json=data)
            if response.status_code == expected_status:
                print_success(f"{description} - Correctly rejected (Status: {response.status_code})")
            else:
                print_error(f"{description} - Expected {expected_status}, got {response.status_code}")
                all_passed = False
        except Exception as e:
            print_error(f"Error testing {description}: {str(e)}")
            all_passed = False
    
    return all_passed

def test_login():
    """Test user login"""
    print_test("User Login")
    
    data = {
        "username": "testuser",
        "password": "password123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", json=data)
        
        if response.status_code == 200:
            result = response.json()
            if 'access_token' in result and 'refresh_token' in result:
                print_success(f"Login successful (Status: {response.status_code})")
                return result['access_token'], result['refresh_token']
            else:
                print_error("Login response missing tokens")
                return None, None
        else:
            print_error(f"Login failed (Status: {response.status_code})")
            print(f"  Response: {response.json()}")
            return None, None
    except Exception as e:
        print_error(f"Login error: {str(e)}")
        return None, None

def test_login_invalid():
    """Test invalid login credentials"""
    print_test("Invalid Login (Should Fail)")
    
    test_cases = [
        ({"username": "testuser", "password": "wrongpassword"}, 401, "Wrong password"),
        ({"username": "nonexistent", "password": "password123"}, 401, "Non-existent user"),
    ]
    
    all_passed = True
    for data, expected_status, description in test_cases:
        try:
            response = requests.post(f"{BASE_URL}/api/auth/login", json=data)
            if response.status_code == expected_status:
                print_success(f"{description} - Correctly rejected (Status: {response.status_code})")
            else:
                print_error(f"{description} - Expected {expected_status}, got {response.status_code}")
                all_passed = False
        except Exception as e:
            print_error(f"Error: {str(e)}")
            all_passed = False
    
    return all_passed

def test_get_current_user(access_token):
    """Test getting current user"""
    print_test("Get Current User")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print_success(f"Get current user successful (Status: {response.status_code})")
            print(f"  Username: {result['user']['username']}")
            return True
        else:
            print_error(f"Get current user failed (Status: {response.status_code})")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_unauthorized_access():
    """Test accessing protected routes without token"""
    print_test("Unauthorized Access (Should Fail)")
    
    endpoints = [
        ("GET", "/api/auth/me"),
        ("GET", "/api/notes"),
        ("POST", "/api/notes"),
    ]
    
    all_passed = True
    for method, endpoint in endpoints:
        try:
            if method == "GET":
                response = requests.get(f"{BASE_URL}{endpoint}")
            elif method == "POST":
                response = requests.post(f"{BASE_URL}{endpoint}", json={})
            
            if response.status_code == 401:
                print_success(f"{method} {endpoint} - Correctly rejected (Status: 401)")
            else:
                print_error(f"{method} {endpoint} - Expected 401, got {response.status_code}")
                all_passed = False
        except Exception as e:
            print_error(f"Error: {str(e)}")
            all_passed = False
    
    return all_passed

def test_create_note(access_token):
    """Test creating a note"""
    print_test("Create Note")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    data = {
        "title": "Test Note",
        "content": "This is a test note"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/notes", headers=headers, json=data)
        
        if response.status_code == 201:
            result = response.json()
            note_id = result['note']['id']
            print_success(f"Note created successfully (Status: {response.status_code})")
            print(f"  Note ID: {note_id}")
            return note_id
        else:
            print_error(f"Create note failed (Status: {response.status_code})")
            print(f"  Response: {response.json()}")
            return None
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return None

def test_get_notes(access_token):
    """Test getting all notes"""
    print_test("Get All Notes (with pagination)")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/api/notes?page=1&per_page=10", headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print_success(f"Get notes successful (Status: {response.status_code})")
            print(f"  Notes count: {len(result['notes'])}")
            print(f"  Total: {result['pagination']['total']}")
            print(f"  Page: {result['pagination']['page']}")
            return True
        else:
            print_error(f"Get notes failed (Status: {response.status_code})")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_get_note(access_token, note_id):
    """Test getting a specific note"""
    print_test("Get Single Note")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/api/notes/{note_id}", headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print_success(f"Get note successful (Status: {response.status_code})")
            print(f"  Title: {result['note']['title']}")
            return True
        else:
            print_error(f"Get note failed (Status: {response.status_code})")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_update_note(access_token, note_id):
    """Test updating a note"""
    print_test("Update Note")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    data = {
        "title": "Updated Test Note",
        "content": "This note has been updated"
    }
    
    try:
        response = requests.put(f"{BASE_URL}/api/notes/{note_id}", headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            print_success(f"Note updated successfully (Status: {response.status_code})")
            print(f"  New title: {result['note']['title']}")
            return True
        else:
            print_error(f"Update note failed (Status: {response.status_code})")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_delete_note(access_token, note_id):
    """Test deleting a note"""
    print_test("Delete Note")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.delete(f"{BASE_URL}/api/notes/{note_id}", headers=headers)
        
        if response.status_code == 200:
            print_success(f"Note deleted successfully (Status: {response.status_code})")
            return True
        else:
            print_error(f"Delete note failed (Status: {response.status_code})")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_access_control():
    """Test that users cannot access each other's notes"""
    print_test("Access Control - User Isolation")
    
    # Create second user
    user2_data = {
        "username": "testuser2",
        "email": "testuser2@example.com",
        "password": "password123"
    }
    
    try:
        # Register second user
        response = requests.post(f"{BASE_URL}/api/auth/register", json=user2_data)
        if response.status_code != 201:
            print_warning("Could not create second user for access control test")
            return False
        
        user2_token = response.json()['access_token']
        
        # Create a note for user2
        headers2 = {"Authorization": f"Bearer {user2_token}"}
        note_data = {"title": "User2's Private Note", "content": "This is private"}
        response = requests.post(f"{BASE_URL}/api/notes", headers=headers2, json=note_data)
        
        if response.status_code != 201:
            print_warning("Could not create note for user2")
            return False
        
        user2_note_id = response.json()['note']['id']
        
        # Try to access user2's note with user1's token
        user1_data = {"username": "testuser", "password": "password123"}
        response = requests.post(f"{BASE_URL}/api/auth/login", json=user1_data)
        user1_token = response.json()['access_token']
        
        headers1 = {"Authorization": f"Bearer {user1_token}"}
        response = requests.get(f"{BASE_URL}/api/notes/{user2_note_id}", headers=headers1)
        
        if response.status_code == 403:
            print_success("Access control working - User1 cannot access User2's note (Status: 403)")
            
            # Try to update
            response = requests.put(f"{BASE_URL}/api/notes/{user2_note_id}", headers=headers1, json={"title": "Hacked"})
            if response.status_code == 403:
                print_success("Access control working - User1 cannot update User2's note (Status: 403)")
            else:
                print_error(f"Expected 403 for update, got {response.status_code}")
                return False
            
            # Try to delete
            response = requests.delete(f"{BASE_URL}/api/notes/{user2_note_id}", headers=headers1)
            if response.status_code == 403:
                print_success("Access control working - User1 cannot delete User2's note (Status: 403)")
                return True
            else:
                print_error(f"Expected 403 for delete, got {response.status_code}")
                return False
        else:
            print_error(f"Access control failed - Expected 403, got {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Access control test error: {str(e)}")
        return False

def test_invalid_token():
    """Test with invalid token"""
    print_test("Invalid Token (Should Fail)")
    
    headers = {"Authorization": "Bearer invalid_token_here"}
    
    try:
        response = requests.get(f"{BASE_URL}/api/notes", headers=headers)
        
        if response.status_code == 401:
            print_success(f"Invalid token correctly rejected (Status: {response.status_code})")
            return True
        else:
            print_error(f"Expected 401, got {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def main():
    """Run all tests"""
    print(f"\n{Colors.BLUE}{'='*60}")
    print("Flask API Authentication Flow Test Suite")
    print(f"{'='*60}{Colors.END}\n")
    
    # Check if server is running
    if not test_health_check():
        print_error("\nPlease start the Flask server first:")
        print("  pipenv run python app.py")
        sys.exit(1)
    
    results = []
    
    # Authentication tests
    access_token, refresh_token, user_id = test_register()
    results.append(("Registration", access_token is not None))
    
    test_register_duplicate()
    test_register_validation()
    
    if access_token:
        test_get_current_user(access_token)
        test_unauthorized_access()
        test_invalid_token()
        
        # Notes CRUD tests
        note_id = test_create_note(access_token)
        if note_id:
            test_get_notes(access_token)
            test_get_note(access_token, note_id)
            test_update_note(access_token, note_id)
            test_delete_note(access_token, note_id)
        
        # Access control test
        test_access_control()
    
    # Test login
    login_token, _ = test_login()
    test_login_invalid()
    
    # Summary
    print(f"\n{Colors.BLUE}{'='*60}")
    print("Test Summary")
    print(f"{'='*60}{Colors.END}\n")
    print("All critical tests completed!")
    print("\nTo test manually with Postman or curl:")
    print("1. Register: POST /api/auth/register")
    print("2. Login: POST /api/auth/login")
    print("3. Use the access_token in Authorization header: Bearer <token>")
    print("4. Test CRUD operations on /api/notes")

if __name__ == "__main__":
    main()

