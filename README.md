# Project Management API

A containerized, production-ready RESTful API for project and task management with JWT authentication, built with **FastAPI**, **PostgreSQL**, **SQLAlchemy ORM**, and the **Repository Pattern**. The entire stack runs via a single `docker-compose up` command.

---

## Table of Contents
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Running Tests](#running-tests)
- [Project Structure](#project-structure)
- [Design Decisions](#design-decisions)

---

## Features

- ✅ **JWT Authentication** — Secure registration and login with bcrypt password hashing
- ✅ **Project CRUD** — Create, read, update, delete projects with ownership enforcement
- ✅ **Task CRUD** — Full task lifecycle management tied to projects
- ✅ **Repository Pattern** — Clean data-access abstraction layer
- ✅ **Input Validation** — Pydantic v2 schemas with descriptive error messages
- ✅ **Pagination** — Paginated project listing with `skip`/`limit` parameters
- ✅ **Docker Compose** — One-command startup with health checks and persistent DB volume
- ✅ **Auto DB Seeding** — Test user and sample project created on first startup
- ✅ **Comprehensive Tests** — Unit tests (service layer) + Integration tests (HTTP cycle)
- ✅ **Interactive Docs** — Swagger UI at `/docs`, ReDoc at `/redoc`

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        FastAPI App                          │
│                                                             │
│  ┌──────────┐    ┌───────────┐    ┌─────────────────────┐  │
│  │  API     │───▶│ Services  │───▶│   Repositories      │  │
│  │ (Routes) │    │ (Business │    │ (Data Access Layer)  │  │
│  │          │    │  Logic)   │    │ UserRepository       │  │
│  │ /auth    │    │           │    │ ProjectRepository     │  │
│  │ /users   │    │ AuthSvc   │    │ TaskRepository        │  │
│  │ /projects│    │ ProjectSvc│    └──────────┬──────────┘  │
│  │ /tasks   │    │ TaskSvc   │               │             │
│  └──────────┘    └───────────┘    ┌──────────▼──────────┐  │
│                                   │   SQLAlchemy ORM    │  │
│  ┌──────────┐                     │   (Models)          │  │
│  │ Security │                     └──────────┬──────────┘  │
│  │ JWT/bcrypt│                               │             │
│  └──────────┘                    ┌───────────▼──────────┐  │
└──────────────────────────────────│    PostgreSQL DB      │──┘
                                   └──────────────────────┘
```

### Layers
| Layer | Responsibility |
|-------|---------------|
| **API** (`src/api/`) | HTTP routing, request/response parsing, status codes |
| **Services** (`src/services/`) | Business logic, authorization checks, orchestration |
| **Repositories** (`src/database/repository.py`) | All ORM/DB operations, no business logic |
| **Models** (`src/database/models.py`) | SQLAlchemy ORM entity definitions |
| **Schemas** (`src/schemas/`) | Pydantic request/response validation |
| **Core** (`src/core/`) | JWT, bcrypt, custom exceptions |

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.12 |
| Framework | FastAPI 0.111 |
| ORM | SQLAlchemy 2.0 |
| Database | PostgreSQL 15 |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Validation | Pydantic v2 |
| Container | Docker + Docker Compose |
| Testing | Pytest + HTTPX TestClient |

---

## Quick Start

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- Git

### 1. Clone and configure

```bash
git clone <your-repo-url>
cd projectManagament
cp .env.example .env
```

> ⚠️ **Important:** Edit `.env` and set a strong `SECRET_KEY` before production use.

### 2. Start the full stack

```bash
docker-compose up --build
```

This will:
1. Pull PostgreSQL 15 image
2. Build the FastAPI Docker image
3. Wait for PostgreSQL to be healthy
4. Start the API on **http://localhost:8000**
5. Automatically create tables and seed test data

### 3. Verify it's running

```bash
curl http://localhost:8000/health
# {"status":"healthy","version":"1.0.0"}
```

Open **http://localhost:8000/docs** in your browser for interactive API documentation.

### 4. Login with seeded test user

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "testuser@example.com", "password": "TestPassword123!"}'
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://user:password@db:5432/project_management_db` | Full PostgreSQL connection string |
| `DB_NAME` | `project_management_db` | Database name |
| `DB_USER` | `user` | Database username |
| `DB_PASSWORD` | `password` | Database password |
| `SECRET_KEY` | *(change this!)* | JWT signing secret |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Token expiry in minutes |
| `DEBUG` | `true` | Enables debug logging |

---

## API Documentation

### Authentication

All authenticated endpoints require the header:
```
Authorization: Bearer <access_token>
```

### Endpoints

#### Auth
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/api/auth/register` | ❌ | Register a new user |
| `POST` | `/api/auth/login` | ❌ | Login and get JWT token |

#### Users
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/users/me` | ✅ | Get current user profile |

#### Projects
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/projects` | ✅ | List owned projects (paginated) |
| `POST` | `/api/projects` | ✅ | Create a new project |
| `GET` | `/api/projects/{id}` | ✅ | Get project details (owner only) |
| `PUT` | `/api/projects/{id}` | ✅ | Update project (owner only) |
| `DELETE` | `/api/projects/{id}` | ✅ | Delete project + tasks (owner only) |

#### Tasks
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/projects/{projectId}/tasks` | ✅ | List tasks in project |
| `POST` | `/api/projects/{projectId}/tasks` | ✅ | Create task in project |
| `GET` | `/api/tasks/{id}` | ✅ | Get task details |
| `PUT` | `/api/tasks/{id}` | ✅ | Update task |
| `DELETE` | `/api/tasks/{id}` | ✅ | Delete task |

### Request/Response Examples

#### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "jane@example.com",
  "password": "SecurePass123!"
}
```
```json
// 201 Created
{
  "id": 1,
  "email": "jane@example.com",
  "is_active": true,
  "created_at": "2026-06-15T10:00:00Z"
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "jane@example.com",
  "password": "SecurePass123!"
}
```
```json
// 200 OK
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Create Project
```http
POST /api/projects
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Website Redesign",
  "description": "Complete overhaul of company website"
}
```
```json
// 201 Created
{
  "id": 1,
  "name": "Website Redesign",
  "description": "Complete overhaul of company website",
  "owner_id": 1,
  "created_at": "2026-06-15T10:00:00Z",
  "updated_at": "2026-06-15T10:00:00Z"
}
```

#### Create Task
```http
POST /api/projects/1/tasks
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Design mockups",
  "description": "Create Figma designs",
  "status": "IN_PROGRESS",
  "due_date": "2026-07-01T00:00:00Z"
}
```
```json
// 201 Created
{
  "id": 1,
  "title": "Design mockups",
  "description": "Create Figma designs",
  "status": "IN_PROGRESS",
  "due_date": "2026-07-01T00:00:00Z",
  "project_id": 1,
  "created_at": "2026-06-15T10:00:00Z",
  "updated_at": "2026-06-15T10:00:00Z"
}
```

### HTTP Status Codes

| Code | Meaning |
|------|---------|
| `200` | OK |
| `201` | Created |
| `204` | No Content (successful delete) |
| `400` | Bad Request |
| `401` | Unauthorized (invalid/missing token) |
| `403` | Forbidden (authenticated but not authorized) |
| `404` | Not Found |
| `409` | Conflict (e.g., duplicate email) |
| `422` | Unprocessable Entity (validation error) |
| `500` | Internal Server Error |

---

## Running Tests

### Option 1: Locally (no Docker required)

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest tests/ -v --tb=short

# Run only unit tests
pytest tests/unit/ -v

# Run only integration tests
pytest tests/integration/ -v

# Run with coverage
pip install pytest-cov
pytest tests/ --cov=src --cov-report=term-missing
```

### Option 2: Inside Docker container

```bash
# With services running
docker-compose exec api pytest tests/ -v --tb=short
```

### Test Coverage Areas

| Area | Tests |
|------|-------|
| Register user | Success, duplicate email, invalid email, short password |
| Login | Success, wrong password, unknown user, inactive user |
| JWT | Create, decode, tampered token |
| Projects | CRUD, pagination, ownership, cross-user forbidden |
| Tasks | CRUD, status transitions, cross-user forbidden |
| Authorization | All protected endpoints reject unauthenticated requests |

---

## Project Structure

```
projectManagament/
├── src/
│   ├── api/                    # API route handlers
│   │   ├── auth.py             # POST /api/auth/register, login
│   │   ├── users.py            # GET /api/users/me
│   │   ├── projects.py         # Project CRUD endpoints
│   │   └── tasks.py            # Task CRUD endpoints
│   ├── core/
│   │   ├── security.py         # bcrypt, JWT, auth dependency
│   │   └── exceptions.py       # Custom exceptions
│   ├── database/
│   │   ├── models.py           # SQLAlchemy ORM models
│   │   ├── session.py          # DB engine & session factory
│   │   ├── repository.py       # Repository pattern implementation
│   │   └── init_db.py          # Table creation & seeding
│   ├── schemas/
│   │   ├── auth.py             # Pydantic auth schemas
│   │   ├── project.py          # Pydantic project schemas
│   │   └── task.py             # Pydantic task schemas
│   ├── services/
│   │   ├── auth_service.py     # Registration & login logic
│   │   ├── project_service.py  # Project business logic
│   │   └── task_service.py     # Task business logic
│   ├── config.py               # Pydantic settings
│   └── main.py                 # FastAPI app factory
├── tests/
│   ├── conftest.py             # Shared fixtures (in-memory SQLite)
│   ├── unit/
│   │   ├── test_auth_service.py
│   │   └── test_project_service.py
│   └── integration/
│       ├── test_api_auth.py
│       ├── test_api_projects.py
│       └── test_api_tasks.py
├── Dockerfile                  # Multi-stage API image
├── docker-compose.yml          # Service orchestration
├── .env.example                # Environment variable template
├── pyproject.toml              # Pytest configuration
├── requirements.txt            # Python dependencies
└── README.md
```

---

## Design Decisions

### Why FastAPI?
FastAPI provides automatic OpenAPI documentation, async support, and excellent Pydantic integration for type-safe request/response validation — ideal for production APIs.

### Why Repository Pattern?
Decouples business logic from database implementation. Services call repository methods without knowing ORM internals, making unit testing trivial (just swap the DB) and the codebase maintainable.

### Why SQLite for tests?
Integration tests run against an in-memory SQLite database (via SQLAlchemy's dialect abstraction), eliminating the need for a running PostgreSQL instance in CI. The production code targets PostgreSQL 15.

### JWT Strategy
Tokens are stateless Bearer tokens signed with HS256. The `sub` claim holds the user's email. Token expiry is configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`.

### Cascade Deletes
`Project` → `Task` uses SQLAlchemy `cascade="all, delete-orphan"`, ensuring tasks are automatically removed when a project is deleted — no orphaned records.

### Multi-stage Dockerfile
Builder stage installs all deps with gcc/libpq-dev. Final stage only copies compiled packages and app source, producing a smaller, more secure image. The app runs as a non-root user.
