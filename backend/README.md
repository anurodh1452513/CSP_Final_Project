# DCATS Backend

This project uses **Django** and **Django REST Framework**.

## Setup Instructions

1.  **Install Dependencies**:
    Navigate to the `backend` folder and run:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run Migrations**:
    Navigate to the inner `dcats_backend` directory (where `manage.py` is located):
    ```bash
    cd dcats_backend
    python manage.py migrate
    ```

3.  **Start the Server**:
    Run the development server:
    ```bash
    python manage.py runserver
    ```
    The API will be available at `http://localhost:8000/`.

4.  **Admin User**:
    You may need to create a superuser to access the admin panel or initial login:
    ```bash
    python manage.py createsuperuser
    ```

## API Structure

-   **Base URL**: `http://localhost:8000/api/`
-   **Dashboard**: `v1/dashboard/`
-   **Cases**: `v1/cases/`
-   **Reports**: `v1/reports/`
-   **Scans**: `v1/scans/`
-   **Auth**: `token/` (Login), `token/refresh/`

## Legacy Files
Files related to an old FastAPI implementation have been moved to `_legacy_fastapi/`. Please ignore them.
