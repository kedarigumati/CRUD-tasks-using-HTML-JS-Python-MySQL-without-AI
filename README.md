# Users CRUD: FastAPI, HTML, JavaScript, and MySQL

A small REST API and single-page interface for creating, viewing, editing, and deleting users. The page and its API are served by the same FastAPI app, so you can use the app from one local address without a frontend development server or client-side page redirects.

## Requirements

- Python 3.10 or newer
- MySQL Server 8.0 or newer, running locally or reachable from your machine

## 1. Create the database and table

Connect to MySQL as a user that can create databases and tables, then run:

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
  passowrd VARCHAR(255) NOT NULL
);
```

The requested column spelling `passowrd` is retained in the database. It stores a salted password hash, not the original password. The additional `id` column is the primary key used to identify a user when editing or deleting one.

## 2. Configure the MySQL connection

From the project folder, create a local `.env` file from the example:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
notepad .env
```

**macOS / Linux**

```sh
cp .env.example .env
```

Set `MYSQL_PASSWORD` to your MySQL password. Change `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, or `MYSQL_DATABASE` if your MySQL setup differs. The database name defaults to `crud-python`. Keep `.env` private; it is excluded from Git.

## 3. Install Python dependencies

Run these commands from the project folder.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, open Command Prompt and run:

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

## 4. Run the app

```sh
python -m uvicorn main:app --reload
```

Open **http://127.0.0.1:8000/** in your browser. Add, search, edit, and delete users without leaving the page. During development, FastAPI's interactive API reference is available at **http://127.0.0.1:8000/docs**.

If you open `static/index.html` with VS Code Live Server instead, keep Uvicorn running and open the Live Server page (usually **http://127.0.0.1:5500/static/index.html**). The page sends API requests to port 8000 in that case; the FastAPI app allows this local Live Server origin.

## API routes

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/users` | Read all users |
| `POST` | `/api/users` | Create a user |
| `PUT` | `/api/users/{id}` | Update a user's details; omitting `password` keeps the current one (the page omits it when left blank) |
| `DELETE` | `/api/users/{id}` | Delete a user |

The API accepts `firstname`, `lastname`, `emailid`, and `password` in JSON. Password hashes are never included in API responses. Email addresses must be unique; a duplicate returns HTTP `409`, and an unknown user ID returns HTTP `404`.

## Troubleshooting

- **Can't connect to MySQL:** Check that the MySQL service is running and that the `.env` host, port, username, and password are correct.
- **Access denied for `root`:** Set `MYSQL_PASSWORD` in `.env` to the password for your MySQL `root` account, then restart Uvicorn. Do not use the example placeholder password.
- **Unknown database:** Run the database/table SQL in step 1. The app does not create the database automatically.
- **Access denied:** Grant the configured MySQL user permission to use `crud-python`.
- **Python module not found:** Activate the virtual environment and run `python -m pip install -r requirements.txt` again.
