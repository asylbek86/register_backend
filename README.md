# Django Registration API Backend

Simple Django backend that provides a JSON API endpoint to register users.

## Installation

Inside this `backend` folder:

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Database setup

```bash
python manage.py makemigrations
python manage.py migrate
```

## Run the development server

```bash
python manage.py runserver
```

The registration endpoint will be available at:

- `http://127.0.0.1:8000/api/register/`

On Android emulator from a Flutter app, use:

- `http://10.0.2.2:8000/api/register/`

### Request format

`POST /api/register/` with JSON body:

```json
{
  "last_name": "Иванов",
  "first_name": "Иван",
  "phone": "+996555123456",
  "password": "secret123"
}
```

The response will be JSON with either a `user` object or validation errors.

