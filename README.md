# Productivity App API

## Project Description

A secure Flask REST API backend for a productivity application. This API provides JWT-based authentication and a user-owned Notes resource with full CRUD operations. Users can register, authenticate, and manage their personal notes with complete data isolation - each user can only access their own notes.

**Key Features:**
- JWT authentication with access and refresh tokens
- User registration and login
- Notes resource with full CRUD operations
- Pagination support for notes listing
- Secure access control ensuring users can only access their own data
- RESTful API design with appropriate HTTP status codes

## Installation Instructions

### 1. Install Dependencies

**Using Pipenv (Recommended):**
```bash
pipenv install
```

**Using pip:**
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables (Optional)

Create a `.env` file in the root directory. If not provided, default values will be used:

```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-this-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-this-in-production
DATABASE_URL=sqlite:///productivity_app.db
```

### 3. Initialize Database Migrations

**First time setup - Initialize migrations repository:**
```bash
pipenv run flask db init
```

**Create initial migration:**
```bash
pipenv run flask db migrate -m "Initial migration"
```

**Apply the migration to create database tables:**
```bash
pipenv run flask db upgrade
```

**Alternative: Use the initialization script:**
```bash
pipenv run python init_db.py
pipenv run flask db upgrade
```

### 4. Seed Database (Optional)

To populate the database with sample users and notes for testing:

```bash
pipenv run python seed.py
```

This creates three test users:
- `alice` / `password123`
- `bob` / `password123`
- `charlie` / `password123`

Each user has sample notes for testing purposes.

## Run Instructions

### Development Mode

**Using Python directly:**
```bash
pipenv run python app.py
```

**Using Flask CLI:**
```bash
pipenv run flask run
```

The API will be available at `http://localhost:5000`

### Production Mode

For production, use a production WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:create_app()
```

## API Endpoints

### Authentication Endpoints

#### Register User
- **Endpoint:** `POST /api/auth/register`
- **Description:** Register a new user account and receive JWT tokens
- **Request Body:**
  ```json
  {
    "username": "string (required, unique)",
    "email": "string (required, unique)",
    "password": "string (required, min 6 characters)"
  }
  ```
- **Response:** `201 Created`
  ```json
  {
    "message": "User registered successfully",
    "user": {
      "id": 1,
      "username": "string",
      "email": "string",
      "created_at": "ISO datetime"
    },
    "access_token": "JWT token",
    "refresh_token": "JWT refresh token"
  }
  ```
- **Error Responses:** `400 Bad Request` (validation error), `409 Conflict` (username/email exists)

#### Login
- **Endpoint:** `POST /api/auth/login`
- **Description:** Authenticate user and receive JWT tokens
- **Request Body:**
  ```json
  {
    "username": "string (username or email)",
    "password": "string"
  }
  ```
- **Response:** `200 OK` (same format as register)
- **Error Responses:** `400 Bad Request` (missing fields), `401 Unauthorized` (invalid credentials)

#### Refresh Token
- **Endpoint:** `POST /api/auth/refresh`
- **Description:** Get a new access token using a valid refresh token
- **Headers:** `Authorization: Bearer <refresh_token>`
- **Response:** `200 OK`
  ```json
  {
    "access_token": "new JWT token"
  }
  ```
- **Error Responses:** `401 Unauthorized` (invalid/expired refresh token)

#### Get Current User
- **Endpoint:** `GET /api/auth/me`
- **Description:** Get information about the currently authenticated user
- **Headers:** `Authorization: Bearer <access_token>`
- **Response:** `200 OK`
  ```json
  {
    "user": {
      "id": 1,
      "username": "string",
      "email": "string",
      "created_at": "ISO datetime"
    }
  }
  ```
- **Error Responses:** `401 Unauthorized` (invalid/missing token), `404 Not Found` (user not found)

### Notes Endpoints

All notes endpoints require authentication. Include the access token in the Authorization header:
```
Authorization: Bearer <access_token>
```

#### Get All Notes
- **Endpoint:** `GET /api/notes`
- **Description:** Get all notes for the current authenticated user with pagination
- **Query Parameters:**
  - `page` (int, optional): Page number (default: 1)
  - `per_page` (int, optional): Items per page (default: 10, max: 100)
- **Headers:** `Authorization: Bearer <access_token>`
- **Response:** `200 OK`
  ```json
  {
    "notes": [
      {
        "id": 1,
        "title": "string",
        "content": "string",
        "user_id": 1,
        "created_at": "ISO datetime",
        "updated_at": "ISO datetime"
      }
    ],
    "pagination": {
      "page": 1,
      "per_page": 10,
      "total": 25,
      "pages": 3,
      "has_next": true,
      "has_prev": false
    }
  }
  ```
- **Error Responses:** `401 Unauthorized` (invalid/missing token)

#### Get Single Note
- **Endpoint:** `GET /api/notes/<note_id>`
- **Description:** Get a specific note by ID (user must own the note)
- **Headers:** `Authorization: Bearer <access_token>`
- **Response:** `200 OK`
  ```json
  {
    "note": {
      "id": 1,
      "title": "string",
      "content": "string",
      "user_id": 1,
      "created_at": "ISO datetime",
      "updated_at": "ISO datetime"
    }
  }
  ```
- **Error Responses:** `401 Unauthorized` (invalid/missing token), `403 Forbidden` (user doesn't own note), `404 Not Found` (note doesn't exist)

#### Create Note
- **Endpoint:** `POST /api/notes`
- **Description:** Create a new note for the current authenticated user
- **Headers:** `Authorization: Bearer <access_token>`
- **Request Body:**
  ```json
  {
    "title": "string (required, max 200 characters)",
    "content": "string (optional)"
  }
  ```
- **Response:** `201 Created`
  ```json
  {
    "message": "Note created successfully",
    "note": {
      "id": 1,
      "title": "string",
      "content": "string",
      "user_id": 1,
      "created_at": "ISO datetime",
      "updated_at": "ISO datetime"
    }
  }
  ```
- **Error Responses:** `400 Bad Request` (validation error), `401 Unauthorized` (invalid/missing token)

#### Update Note
- **Endpoint:** `PUT /api/notes/<note_id>`
- **Description:** Update an existing note (user must own the note)
- **Headers:** `Authorization: Bearer <access_token>`
- **Request Body:**
  ```json
  {
    "title": "string (optional, max 200 characters)",
    "content": "string (optional)"
  }
  ```
- **Response:** `200 OK`
  ```json
  {
    "message": "Note updated successfully",
    "note": {
      "id": 1,
      "title": "string",
      "content": "string",
      "user_id": 1,
      "created_at": "ISO datetime",
      "updated_at": "ISO datetime"
    }
  }
  ```
- **Error Responses:** `400 Bad Request` (validation error), `401 Unauthorized` (invalid/missing token), `403 Forbidden` (user doesn't own note), `404 Not Found` (note doesn't exist)

#### Delete Note
- **Endpoint:** `DELETE /api/notes/<note_id>`
- **Description:** Delete a note (user must own the note)
- **Headers:** `Authorization: Bearer <access_token>`
- **Response:** `200 OK`
  ```json
  {
    "message": "Note deleted successfully"
  }
  ```
- **Error Responses:** `401 Unauthorized` (invalid/missing token), `403 Forbidden` (user doesn't own note), `404 Not Found` (note doesn't exist)

### Utility Endpoints

#### Health Check
- **Endpoint:** `GET /api/health`
- **Description:** Check if the API is running
- **Response:** `200 OK`
  ```json
  {
    "status": "healthy",
    "message": "API is running"
  }
  ```

#### Root Endpoint
- **Endpoint:** `GET /`
- **Description:** Get API information and available endpoints
- **Response:** `200 OK`
  ```json
  {
    "message": "Productivity App API",
    "version": "1.0.0",
    "endpoints": {
      "auth": "/api/auth",
      "notes": "/api/notes",
      "health": "/api/health"
    }
  }
  ```

## HTTP Status Codes

The API uses standard HTTP status codes:

- `200 OK` - Successful GET, PUT, DELETE operations
- `201 Created` - Successful POST (resource created)
- `400 Bad Request` - Invalid input data or validation error
- `401 Unauthorized` - Missing, invalid, or expired authentication token
- `403 Forbidden` - User doesn't have permission to access the resource
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource already exists (e.g., duplicate username/email)
- `500 Internal Server Error` - Server error

## Security Features

- **Password Hashing:** All passwords are hashed using bcrypt before storage
- **JWT Tokens:** Secure token-based authentication with expiration
- **Access Control:** Users can only access their own notes
- **Input Validation:** All endpoints validate input data
- **CORS Enabled:** Configured for frontend integration

## Testing

See `test_instructions.md` for detailed testing instructions and `test_api.py` for automated testing.

## License

This project is for educational purposes.
