# API Testing Summary

This document summarizes the testing setup for the Flask API authentication flow and access control.

## Test Files Created

1. **`test_api.py`** - Automated test script that tests all endpoints
2. **`test_instructions.md`** - Detailed manual testing instructions for Postman/cURL

## Quick Start Testing

### 1. Start the Server

```bash
# Install dependencies (if not already done)
pipenv install

# Set up database
pipenv run flask db init
pipenv run flask db migrate -m "Initial migration"
pipenv run flask db upgrade
pipenv run python seed.py

# Start the server
pipenv run python app.py
```

### 2. Run Automated Tests

In a new terminal:

```bash
pipenv run python test_api.py
```

The test script will:
- ✅ Test health check
- ✅ Test user registration (success and validation)
- ✅ Test user login (success and failure)
- ✅ Test token validation
- ✅ Test unauthorized access (should fail with 401)
- ✅ Test invalid tokens (should fail with 401)
- ✅ Test CRUD operations on notes
- ✅ Test access control (users cannot access each other's notes)
- ✅ Verify all HTTP status codes are correct

## Test Coverage

### Authentication Flow Tests

| Test | Expected Status | Description |
|------|---------------|-------------|
| Register new user | 201 | Returns access_token and refresh_token |
| Register duplicate user | 409 | Username/email already exists |
| Register with missing fields | 400 | Validation error |
| Register with short password | 400 | Password too short |
| Login with valid credentials | 200 | Returns tokens |
| Login with wrong password | 401 | Unauthorized |
| Login with non-existent user | 401 | Unauthorized |
| Get current user with valid token | 200 | Returns user data |
| Get current user without token | 401 | Unauthorized |
| Get current user with invalid token | 401 | Invalid token |

### Notes CRUD Tests

| Test | Expected Status | Description |
|------|---------------|-------------|
| Create note with valid token | 201 | Note created |
| Create note without token | 401 | Unauthorized |
| Get all notes with valid token | 200 | Returns paginated notes |
| Get all notes without token | 401 | Unauthorized |
| Get single note (own) | 200 | Returns note |
| Get single note (other user's) | 403 | Forbidden |
| Update note (own) | 200 | Note updated |
| Update note (other user's) | 403 | Forbidden |
| Delete note (own) | 200 | Note deleted |
| Delete note (other user's) | 403 | Forbidden |

### Access Control Tests

The test script verifies:
- ✅ Users can only see their own notes in the list
- ✅ Users cannot GET other users' notes (403)
- ✅ Users cannot UPDATE other users' notes (403)
- ✅ Users cannot DELETE other users' notes (403)

## Manual Testing with Postman

See `test_instructions.md` for detailed Postman instructions including:
- Step-by-step endpoint testing
- Access control testing scenarios
- Error response verification
- Postman collection setup

## Expected HTTP Status Codes

All endpoints return appropriate status codes:

- **200 OK** - Successful GET, PUT, DELETE operations
- **201 Created** - Successful POST (resource created)
- **400 Bad Request** - Invalid input data
- **401 Unauthorized** - Missing/invalid/expired token
- **403 Forbidden** - User doesn't own the resource
- **404 Not Found** - Resource not found
- **409 Conflict** - Resource already exists
- **500 Internal Server Error** - Server error

## Verification Checklist

After running tests, verify:

- [ ] Health check returns 200
- [ ] Registration works and returns tokens
- [ ] Duplicate registration returns 409
- [ ] Login works and returns tokens
- [ ] Invalid login returns 401
- [ ] Unauthorized requests return 401
- [ ] Invalid tokens return 401
- [ ] Can create notes with valid token
- [ ] Can only see own notes
- [ ] Cannot access other user's notes (403)
- [ ] Cannot update other user's notes (403)
- [ ] Cannot delete other user's notes (403)
- [ ] Pagination works correctly
- [ ] All error messages are clear

## Test Results Interpretation

### Successful Test Run

When all tests pass, you should see:
```
✓ Health check passed
✓ Registration successful
✓ Login successful
✓ Get current user successful
✓ Note created successfully
✓ Access control working
```

### Common Issues

1. **Connection Error**: Make sure Flask server is running on port 5000
2. **401 Errors**: Check that tokens are being generated correctly
3. **403 Errors**: Verify access control is working (this is expected for cross-user access)
4. **Database Errors**: Run migrations and seed script

## Next Steps

1. Run the automated test script to verify all functionality
2. Use Postman to manually test the API
3. Test with the provided frontend (if available)
4. Verify all status codes match expected values
5. Confirm unauthorized users cannot access data

