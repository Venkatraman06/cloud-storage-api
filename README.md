# Cloud Storage API

A Google Drive-style cloud storage REST API built with **Django REST Framework**, **PostgreSQL**, and **JWT authentication**.

## Features

- **Authentication** — Register, login, and JWT-based token auth (access + refresh tokens)
- **File Storage** — Upload, download, rename, and soft-delete files
- **Folder Management** — Create and organise nested folders
- **File Sharing** — Share files with other users
- **Versioning** — Automatic file version tracking on uploads
- **Trash / Soft Delete** — Deleted files go to trash and can be restored

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 4.x + Django REST Framework |
| Auth | JWT via `djangorestframework-simplejwt` |
| Database | PostgreSQL |
| Task Queue | Celery + Redis |
| Config | `python-decouple` |

## Project Structure

```
cloud_storage/
├── accounts/       # User registration & JWT auth
├── storage/        # File & folder management
├── sharing/        # File sharing between users
├── versioning/     # File version history
├── trash/          # Soft-delete / restore
├── core/           # Django settings, root URLs
├── manage.py
├── requirements.txt
└── .env.example
```

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL
- Redis (for Celery)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/cloud_storage.git
   cd cloud_storage
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   # source venv/bin/activate   # Mac/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your own DB credentials and secret key
   ```

5. **Create the PostgreSQL database**
   ```sql
   CREATE DATABASE cloud_storage_db;
   ```

6. **Run migrations**
   ```bash
   python manage.py migrate
   ```

7. **Start the development server**
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### Auth — `/api/auth/`
| Method | Endpoint | Description |
|---|---|---|
| POST | `/register/` | Create a new account |
| POST | `/login/` | Get access + refresh tokens |
| POST | `/token/refresh/` | Refresh access token |

### Storage — `/api/storage/`
| Method | Endpoint | Description |
|---|---|---|
| GET | `/files/` | List all files |
| POST | `/files/` | Upload a file |
| GET | `/files/<id>/` | Download / view a file |
| DELETE | `/files/<id>/` | Soft-delete a file |
| GET | `/folders/` | List all folders |
| POST | `/folders/` | Create a folder |

### Sharing — `/api/sharing/`
| Method | Endpoint | Description |
|---|---|---|
| POST | `/share/` | Share a file with a user |

### Versioning — `/api/versioning/`
| Method | Endpoint | Description |
|---|---|---|
| GET | `/versions/<file_id>/` | List version history of a file |

### Trash — `/api/trash/`
| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | List trashed files |
| POST | `/restore/<id>/` | Restore a file from trash |

## Environment Variables

See `.env.example` for all required variables. Never commit your actual `.env` file.

## Author

Venkatraman R P — [GitHub](https://github.com/Venkatraman06) · [LinkedIn](https://linkedin.com/in/venkatraman-rp06)