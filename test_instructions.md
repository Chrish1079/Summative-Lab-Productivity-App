# API Testing Instructions

This document provides instructions for testing the Flask API authentication flow and access control.

## Prerequisites

1. Install dependencies:
   ```bash
   pipenv install
   ```

2. Set up database:
   ```bash
   pipenv run flask db init
   pipenv run flask db migrate -m "Initial migration"
   pipenv run flask db upgrade
   pipenv run python seed.py
   ```

3. Start the Flask server:
   ```bash
   pipenv run python app.py
   ```

The server will run on `http://localhost:5000`

## Automated Testing

Run the automated test script:

```bash
pipenv run python test_api.py
```

This script tests:
- Health check
- User registration
- User login
- Token validation
- Unauthorized access
- CRUD operations
- Access control (user isolation)
- Error handling

## Manual Testing with Postman

### 1. Health Check

**Request:**
```
GET http://localhost:5000/api/health
```

**Expected Response:**
- Status: `200 OK`
- Body: `{"status": "healthy", "message": "API is running"}`

### 2. Register User

**Request:**
```
POST http://localhost:5000/api/auth/register
Content-Type: application/json

{
  "username": "testuser",
  "email": "testuser@example.com",
  "password": "password123"
}
```

**Expected Response:**
- Status: `201 Created`
- Body contains: `access_token`, `refresh_token`, `user` object

**Test Invalid Registration:**
- Missing fields → `400 Bad Request`
- Duplicate username → `409 Conflict`
- Password too short → `400 Bad Request`

### 3. Login

**Request:**
```
POST http://localhost:5000/api/auth/login
Content-Type: application/json

{
  "username": "testuser",
  "password": "password123"
}
```

**Expected Response:**
- Status: `200 OK`
- Body contains: `access_token`, `refresh_token`, `user` object

**Test Invalid Login:**
- Wrong password → `401 Unauthorized`
- Non-existent user → `401 Unauthorized`

### 4. Get Current User

**Request:**
```
GET http://localhost:5000/api/auth/me
Authorization: Bearer <access_token>
```

**Expected Response:**
- Status: `200 OK`
- Body: `{"user": {...}}`

**Test Without Token:**
- No Authorization header → `401 Unauthorized`

### 5. Create Note

**Request:**
```
POST http://localhost:5000/api/notes
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "title": "My First Note",
  "content": "This is my note content"
}
```

**Expected Response:**
- Status: `201 Created`
- Body: `{"message": "Note created successfully", "note": {...}}`

**Test Without Token:**
- No Authorization header → `401 Unauthorized`

### 6. Get All Notes (with Pagination)

**Request:**
```
GET http://localhost:5000/api/notes?page=1&per_page=10
Authorization: Bearer <access_token>
```

**Expected Response:**
- Status: `200 OK`
- Body: `{"notes": [...], "pagination": {...}}`

**Test Pagination:**
- `?page=1&per_page=5` → Returns 5 notes per page
- `?page=2` → Returns second page

### 7. Get Single Note

**Request:**
```
GET http://localhost:5000/api/notes/<note_id>
Authorization: Bearer <access_token>
```

**Expected Response:**
- Status: `200 OK`
- Body: `{"note": {...}}`

### 8. Update Note

**Request:**
```
PUT http://localhost:5000/api/notes/<note_id>
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "title": "Updated Title",
  "content": "Updated content"
}
```

**Expected Response:**
- Status: `200 OK`
- Body: `{"message": "Note updated successfully", "note": {...}}`

### 9. Delete Note

**Request:**
```
DELETE http://localhost:5000/api/notes/<note_id>
Authorization: Bearer <access_token>
```

**Expected Response:**
- Status: `200 OK`
- Body: `{"message": "Note deleted successfully"}`

## Access Control Testing

### Test User Isolation

1. **Register User 1:**
   ```json
   POST /api/auth/register
   {
     "username": "alice",
     "email": "alice@example.com",
     "password": "password123"
   }
   ```
   Save `access_token` as `alice_token`

2. **Register User 2:**
   ```json
   POST /api/auth/register
   {
     "username": "bob",
     "email": "bob@example.com",
     "password": "password123"
   }
   ```
   Save `access_token` as `bob_token`

3. **Create Note as Alice:**
   ```json
   POST /api/notes
   Authorization: Bearer <alice_token>
   {
     "title": "Alice's Note",
     "content": "Private"
   }
   ```
   Save `note_id` as `alice_note_id`

4. **Try to Access Alice's Note as Bob:**
   ```json
   GET /api/notes/<alice_note_id>
   Authorization: Bearer <bob_token>
   ```
   **Expected:** `403 Forbidden` - "Access denied. You do not own this note."

5. **Try to Update Alice's Note as Bob:**
   ```json
   PUT /api/notes/<alice_note_id>
   Authorization: Bearer <bob_token>
   {
     "title": "Hacked"
   }
   ```
   **Expected:** `403 Forbidden`

6. **Try to Delete Alice's Note as Bob:**
   ```json
   DELETE /api/notes/<alice_note_id>
   Authorization: Bearer <bob_token>
   ```
   **Expected:** `403 Forbidden`

7. **Verify Bob Only Sees His Own Notes:**
   ```json
   GET /api/notes
   Authorization: Bearer <bob_token>
   ```
   **Expected:** Only Bob's notes in the response, not Alice's

## Testing Error Responses

### Invalid Token
```
GET /api/notes
Authorization: Bearer invalid_token
```
**Expected:** `401 Unauthorized` - "Invalid token"

### Expired Token
Wait for token to expire (1 hour) or use an old token.
**Expected:** `401 Unauthorized` - "Token has expired"

### Missing Token
```
GET /api/notes
(No Authorization header)
```
**Expected:** `401 Unauthorized` - "Authorization token is required"

### Non-existent Note
```
GET /api/notes/99999
Authorization: Bearer <valid_token>
```
**Expected:** `404 Not Found`

### Invalid Note ID Format
```
GET /api/notes/abc
Authorization: Bearer <valid_token>
```
**Expected:** `404 Not Found` (Flask route doesn't match)

## Testing with cURL

### Register
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"password123"}'
```

### Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"password123"}'
```

### Get Notes (replace TOKEN with actual token)
```bash
curl -X GET http://localhost:5000/api/notes \
  -H "Authorization: Bearer TOKEN"
```

### Create Note
```bash
curl -X POST http://localhost:5000/api/notes \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"My Note","content":"Note content"}'
```

## Expected HTTP Status Codes Summary

- `200 OK` - Successful GET, PUT, DELETE
- `201 Created` - Successful POST (create)
- `400 Bad Request` - Invalid input data
- `401 Unauthorized` - Missing/invalid/expired token
- `403 Forbidden` - User doesn't own the resource
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource already exists (duplicate username/email)
- `500 Internal Server Error` - Server error

## Postman Collection

You can create a Postman collection with:

1. **Environment Variables:**
   - `base_url`: `http://localhost:5000`
   - `access_token`: (set after login/register)

2. **Pre-request Script (for authenticated requests):**
   ```javascript
   pm.request.headers.add({
     key: 'Authorization',
     value: 'Bearer ' + pm.environment.get('access_token')
   });
   ```

3. **Tests (for login/register):**
   ```javascript
   if (pm.response.code === 200 || pm.response.code === 201) {
     var jsonData = pm.response.json();
     pm.environment.set("access_token", jsonData.access_token);
   }
   ```

## Verification Checklist

- [ ] Health check returns 200
- [ ] Registration returns 201 with tokens
- [ ] Duplicate registration returns 409
- [ ] Login returns 200 with tokens
- [ ] Invalid login returns 401
- [ ] Unauthorized access returns 401
- [ ] Invalid token returns 401
- [ ] Can create note with valid token
- [ ] Can get own notes only
- [ ] Cannot access other user's notes (403)
- [ ] Cannot update other user's notes (403)
- [ ] Cannot delete other user's notes (403)
- [ ] Pagination works correctly
- [ ] All CRUD operations work
- [ ] Error messages are clear and helpful

