# CST1510_CW2 – Data Management Application

This application is a Python-based data management system that allows users to register, log in, and manage records stored in an SQLite database. It provides functionality for searching, viewing, adding, updating, and deleting records, with user authentication to control access.

**Data:** The application uses the provided `raw.csv` dataset, which is imported into an SQLite database (`DATA/app.db`) for storage and management.

## Run it

```bash
# Install the required dependencies
python -m pip install -r requirements.txt

# Run the application
python main.py
```

Make sure you are running the commands from the project directory and that the required data files are available.

## What is in it

| File / Folder | Job |
|---|---|
| `main.py` | Main application entry point. |
| `app_model/` | Contains the application's core Python modules. |
| `app_model/db.py` | Handles database connections. |
| `app_model/schema.py` | Creates and manages the database tables. |
| `app_model/users.py` | Handles user registration, login and password verification. |
| `app_model/records.py` | Provides record management, searching and CRUD operations. |
| `DATA/raw.csv` | Original dataset supplied for the project. |
| `DATA/app.db` | SQLite database containing the application data. |
| `requirements.txt` | Lists the Python packages required to run the application. |

## Main Features

- User registration and login.
- Secure password hashing using bcrypt.
- SQLite database integration.
- Importing CSV data into the database.
- Viewing and searching records.
- Adding new records.
- Updating existing records.
- Deleting records.
- Username validation and duplicate account prevention.

## Technologies Used

- Python
- SQLite
- Pandas
- CSV
- Bcrypt
- Pytest

## Testing

The application can be tested using pytest.

```bash
python -m pytest
```

Make sure pytest is installed before running the tests:

```bash
python -m pip install pytest
```