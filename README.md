# Users CRUD: FastAPI, HTML, JavaScript, and MySQL

A small full-stack user directory. The FastAPI backend exposes a JSON API, the browser interface uses HTML/CSS/JavaScript, and MySQL stores user records. You can create, list, search, edit, and delete users.

## Features and implementation

- **Frontend:** `static/index.html`, `static/styles.css`, and `static/app.js` implement the single-page interface. JavaScript calls the API with `fetch`, renders results, and displays request errors.
- **Backend:** `main.py` defines FastAPI routes, validates request bodies with Pydantic, and uses a dependency to open and close MySQL connections.
- **Database:** MySQL stores user IDs, names, email addresses, and password hashes. SQL values are passed as parameters rather than interpolated into query strings.
- **Passwords:** New passwords are salted and hashed with PBKDF2-HMAC-SHA256 before storage. The API never returns password hashes. This project does not implement sign-in or authentication.

## Requirements

- Python 3.10 or newer
- MySQL Server 8.0 or newer

## Installation and setup

Run commands from the repository folder.

### 1. Create the MySQL database and table

Connect to MySQL using a client such as MySQL Workbench or the `mysql` command-line client, then run:

```sql
CREATE DATABASE IF NOT EXISTS `crud-python`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `crud-python`;

CREATE TABLE IF NOT EXISTS users (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  firstname VARCHAR(100) NOT NULL,
  lastname VARCHAR(100) NOT NULL,
  emailid VARCHAR(254) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL
);
```

The column name must be `password` (not `passowrd`), because that is the name used by the application. If you created the table earlier with the misspelled column, correct it once with:

```sql
ALTER TABLE users CHANGE COLUMN passowrd password VARCHAR(255) NOT NULL;
```

### 2. Configure the database connection

Create a `.env` file in the repository root. The application reads these optional settings; update the password and any values that differ in your local MySQL setup:

```dotenv
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud-python
```

Keep your real `.env` private; it is excluded from Git. `MYSQL_PASSWORD` is the password for the MySQL account, not a password for the web application.

### 3. Create a virtual environment and install dependencies

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

**macOS / Linux**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 4. Start the application

```sh
python -m uvicorn main:app --reload
```

Open <http://127.0.0.1:8000/>. FastAPI's interactive API documentation is at <http://127.0.0.1:8000/docs>. Keep the terminal running while using the app.

The API also works if you serve `static/index.html` with VS Code Live Server: start Uvicorn, then open the Live Server page (commonly <http://127.0.0.1:5500/static/index.html>). The backend allows the local Live Server origins configured in `main.py`.

## API and examples

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/users` | Return all users (without passwords) |
| `POST` | `/api/users` | Create a user |
| `PUT` | `/api/users/{id}` | Update a user's name/email and optionally password |
| `DELETE` | `/api/users/{id}` | Delete a user |

Create a user by sending JSON to `POST /api/users`:

```json
{
  "firstname": "Maya",
  "lastname": "Patel",
  "emailid": "maya@example.com",
  "password": "example-password"
}
```

In browser JavaScript, the UI sends requests in this form:

```javascript
const response = await fetch("/api/users", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    firstname: "Maya",
    lastname: "Patel",
    emailid: "maya@example.com",
    password: "example-password",
  }),
});

if (!response.ok) {
  throw new Error(`Request failed (${response.status}).`);
}
```

The backend validates names, email addresses, and password length before inserting the record. It returns `201 Created` for a successful create, `409 Conflict` for a duplicate email, and `404 Not Found` when an update or delete targets a missing ID. For an update, omit `password` or send it as an empty string to keep the existing password.

## Troubleshooting

- **Can't connect to MySQL:** Confirm the MySQL service is running and that `.env` has the correct host, port, username, and password. Restart Uvicorn after changing `.env`.
- **Unknown database or table:** Run the SQL in step 1 and confirm the table has a `password` column.
- **Access denied:** Check the MySQL credentials and ensure that account has access to the `crud-python` database.
- **Python module not found:** Activate the virtual environment and rerun `python -m pip install -r requirements.txt`.
- **Port already in use:** Stop the other process using port 8000 or start Uvicorn on another port, for example `python -m uvicorn main:app --reload --port 8001`.

## Interview preparation

- [Full-stack project interview questions and answers](FULLSTACK_PROJECT_INTERVIEW.md)
- [Python and general full-stack interview questions and answers](PYTHON_FULLSTACK_INTERVIEW.md)
