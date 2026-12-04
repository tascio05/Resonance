# 🎧 Resonance — Audio Streaming Backend API

RESTful backend API for a music catalog and social platform built with **Python**, **FastAPI**, **PostgreSQL** and **Docker**, following a strict **Service Layer pattern**.

---

## Key features
- **Authentication:** Stateless JWT access token authentication.
- **Role-Based Access Control (RBAC):** Three distinct roles (`Listener`, `Musician`, and `Admin`):
  - **Listeners** can browse and stream public songs and manage their favourites.
  - **Musicians** can do everything Listeners do, plus upload and manage their own tracks.
  - **Admins** can moderate the platform by soft-deleting songs and user accounts.
- **Audio Metadata Extraction:** Automatic track duration calculation on upload via `mutagen`.
- **Favourites Playlist:** Users can bookmark and retrieve their favourite public tracks.
- **Idempotent Seeding:** Automatic creation of a default `Admin` account on application startup (`seeder.py`).

---

## Tech Stack
- **Language:** Python 3.12
- **Framework:** FastAPI
- **Database & ORM:** PostgreSQL, SQLAlchemy 2.0, Alembic
- **Testing & Code Quality:** Pytest, Ruff (linter & formatter)
- **DevOps & CI:** Docker, Docker Compose, GitHub Actions CI

---

## Database and Project Architecture
### **Database architecture:**
![DB Schemas](./docs/entity-relationship_diagram.png)

### **Layers architecture:**
```text
├── alembic/
│   ├── env.py
│   └── versions/
├── docs/
│   └── entity-relationship_diagram.png
├── src/
│   └── backend/
│       ├── api/                  # REST controllers & route handlers
│       │   ├── songs_controller.py
│       │   └── users_controller.py
│       ├── core/                 # App settings, JWT auth & RBAC
│       │   ├── config.py
│       │   └── security.py
│       ├── database/             # ORM models, session & idempotent seeder
│       │   ├── models.py
│       │   ├── seeder.py
│       │   └── session.py
│       ├── services/             # Business logic & audio metadata extraction
│       │   ├── songs_services.py
│       │   └── users_services.py
│       ├── main.py
│       └── schemas.py            # Pydantic request/response schemas
├── tests/
│   ├── integration/              # End-to-end API & DB tests
│   │   ├── test_songs.py
│   │   └── test_users.py
│   ├── unit/                     # Isolated security & JWT unit tests
│   │   └── test_security.py
│   └── conftest.py
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## Getting Started

### Prerequisites
- [Docker](https://www.docker.com/) & Docker Compose installed on your machine.

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/tascio05/resonance.git](https://github.com/tascio05/resonance.git)
   cd resonance
   ```

2. **Configure environment variables:**
    ```bash
    cp .env.example .env
    ```

3. **Generate a secure `SECRET_KEY` and paste it into your `.env` file**
    ```bash
    python3 -c "import secrets; print(secrets.token_hex(32))"
    ```

4. **Build and start the services:**
    ```bash
    docker compose up --build
    ```

Once running, the API is available at `http://localhost:8000` and the interactive Swagger UI documentation can be accessed at:

- Swagger UI: `http://localhost:8000/docs`

- ReDoc: `http://localhost:8000/redoc`

> **Default Admin Account**:
On startup, the database seeder automatically creates an initial `Admin` user using the credentials defined in your .env file (`ADMIN_USERNAME` and `ADMIN_PASSWORD`).

---

## Running Tests & Linting

To run the test suite and linter locally (inside your virtual environment):

```bash
# Run automated unit and integration tests
pytest -v -p no:warnings

# Check code style and linting issues
ruff check .

# Auto-fix linting issues
ruff check --fix .
```
---

## API Endpoints Overview
### Users & Authentication (`/api/users`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/users/register` | Public | Register a new user (`Listener` role by default) |
| `POST` | `/api/users/login` | Public | Authenticate user and return a JWT access token |
| `PATCH` | `/api/users/me/role` | Authenticated | Switch current user role (`Listener` / `Musician`) |
| `GET` | `/api/users/me/favourites` | Authenticated | Retrieve paginated favourite songs of the current user |
| `DELETE` | `/api/users/{user_id}` | `Admin` | Soft delete a user account by ID |

### Songs & Favourites (`/api/songs`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/songs/` | `Musician` | Upload an audio track and extract duration metadata |
| `GET` | `/api/songs/` | Authenticated | Retrieve paginated list of public songs |
| `GET` | `/api/songs/{song_id}` | Authenticated | Retrieve a public song or own private song by ID |
| `DELETE` | `/api/songs/{song_id}` | Owner / `Admin` | Soft delete a song by ID |
| `POST` | `/api/songs/{song_id}/favourites` | Authenticated | Add a public song to favourites |
| `DELETE` | `/api/songs/{song_id}/favourites` | Authenticated | Remove a song from favourites |