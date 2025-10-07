# Movie Booking Django API

This is a Django REST Framework application for managing movie bookings, shows, and user authentication.

## Features

This application implements the following core functionalities:

- User registration and JWT-based authentication.
- Management of movies, shows, and bookings.
- API endpoints for listing movies, viewing show details, booking seats, listing user bookings, and cancelling bookings.

### Models

- **`Movie`**: `title`, `duration_minutes`
- **`Show`**: `movie` (FK), `screen_name`, `date_time`, `total_seats`
- **`Booking`**: `user` (FK), `show` (FK), `seat_number` (Char), `status` (booked/cancelled), `created_at`

## Setup Instructions

Follow these steps to get the application up and running on your local machine.

### Prerequisites

- Python 3.8+
- pip (Python package installer)
- virtualenv (recommended for dependency management)

### 1. Clone the repository (if applicable)

```bash
git clone <your-repository-url>
cd booking
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install django djangorestframework djangorestframework-simplejwt drf-spectacular
```

### 4. Apply Database Migrations

This will create the necessary database tables. 
**Note:** Due to some environmental issues during development, manual database schema adjustment might be necessary if you encounter errors related to `seat_number` type.

```bash
python manage.py makemigrations movie_booking_app
python manage.py migrate
```

### 5. Create a Superuser

Required to access the Django Admin panel and initially add data.

```bash
python manage.py createsuperuser
```
Follow the prompts to create your superuser account.

### 6. Run the Development Server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

## API Endpoints

All API endpoints are prefixed with `/api/`.

### User Management

- **`POST /api/signup/`**
  - **Description:** Register a new user.
  - **Request Body (JSON):** `{"username": "string", "email": "string", "password": "string"}`
  - **Response:** User details with ID.

- **`POST /api/login/`**
  - **Description:** Authenticate user and return JWT `access` and `refresh` tokens.
  - **Request Body (JSON):** `{"username": "string", "password": "string"}`
  - **Response:** `{"refresh": "string", "access": "string"}`

### Movies & Shows

- **`GET /api/movies/`**
  - **Description:** List all movies.
  - **Authentication:** JWT or Session.
  - **Response:** List of Movie objects.

- **`GET /api/movies/<id>/shows/`**
  - **Description:** List all shows for a specific movie.
  - **Authentication:** JWT or Session.
  - **Response:** List of Show objects.

### Bookings

- **`POST /api/shows/<id>/book/`**
  - **Description:** Book a seat for a specific show.
  - **Authentication:** JWT or Session.
  - **Request Body (JSON):** `{"seat_number": "string"}` (e.g., `"A1"`)
  - **Response:** New Booking object.

- **`GET /api/my-bookings/`**
  - **Description:** List all bookings for the currently logged-in user.
  - **Authentication:** JWT or Session.
  - **Response:** List of Booking objects.

- **`POST /api/bookings/<id>/cancel/`**
  - **Description:** Cancel an existing booking.
  - **Authentication:** JWT or Session.
  - **Request Body:** None (booking ID is in URL).
  - **Response:** Updated Booking object with `status: "cancelled"`.

## Authentication

This API supports two types of authentication:

1.  **JWT (JSON Web Token) Authentication**: Primarily for API clients (e.g., mobile apps, other services, `curl`, Postman).
    - Obtain `access` and `refresh` tokens from `/api/login/`.
    - Include the `access` token in the `Authorization` header of subsequent requests: `Authorization: Bearer <your_access_token>`.

2.  **Session Authentication**: Primarily for browser-based interaction with the Django REST Framework's browsable API.
    - Log in once through the Django Admin (`/admin/`) or the browsable API's login form.
    - Your browser will maintain an authenticated session (via cookies).

## Swagger UI Documentation

Interactive API documentation is available via Swagger UI:

- **Swagger UI:** `http://127.0.0.1:8000/api/schema/swagger-ui/`

This UI allows you to view all endpoints, inspect their schemas, and make test requests directly from your browser. Remember to use the "Authorize" button to provide your JWT token for testing protected endpoints.

## Testing the API

After setting up the application and running the server:

1.  **Create a non-superuser:** `POST /api/signup/` (e.g., username: `testuser`, password: `testpass`)
2.  **Login to get JWT:** `POST /api/login/` with `testuser` credentials to get `access` token.
3.  **Use Django Admin to add data:** Log in as your superuser (`/admin/`) to add Movies and Shows.
4.  **Explore endpoints:** Use `curl` (in Linux/Git Bash) or `Invoke-WebRequest` (in PowerShell) for programmatic testing, or your browser with session authentication for visual testing.

   **Example (PowerShell to get movies after login):
    ```powershell
    $loginResponse = Invoke-WebRequest -Uri http://127.0.0.1:8000/api/login/ -Method POST -Headers @{"Content-Type"="application/json"} -Body '{"username": "testuser", "password": "testpass"}'
    $accessToken = ($loginResponse.Content | ConvertFrom-Json).access
    Invoke-WebRequest -Uri http://127.0.0.1:8000/api/movies/ -Method GET -Headers @{"Authorization"="Bearer $($accessToken)"} | Select-Object -ExpandProperty Content
    ```

## Known Issues

-   **Database Schema Inconsistency for `seat_number`**: Due to environmental issues during development, the `seat_number` field in `movie_booking_app.models.Booking` is a `CharField` in the code, but database schema may still have it as an `IntegerField`. If you encounter a database error when booking (e.g., "invalid literal for int() with base 10: 'A1'"), you will need to manually alter the `seat_number` column in your `db.sqlite3` (or other) database file to `TEXT` type.
