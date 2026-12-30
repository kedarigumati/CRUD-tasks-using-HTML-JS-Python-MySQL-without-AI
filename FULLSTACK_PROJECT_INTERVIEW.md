# Full-Stack CRUD Project: Interview Questions and Answers

Use these answers to explain the implementation in this repository. Adapt the wording to your own experience, and be clear about features that are not implemented.

## 1. What does this application do?

It is a user-directory CRUD application. A browser UI lets a user create, view, search, update, and delete records. The UI calls a FastAPI JSON API, which validates requests and reads or writes records in MySQL.

## 2. What technologies and architecture does it use?

The frontend is plain HTML, CSS, and JavaScript. FastAPI serves the page and API from one Python application, and MySQL provides persistent storage. The browser makes HTTP requests to routes under `/api/users`; the backend handles validation and database operations.

## 3. How does creating a user work?

The form handler in `static/app.js` reads the form values and sends a JSON `POST` request to `/api/users`. FastAPI validates the body as `UserCreate`, hashes the password, and inserts the user with a parameterized SQL query. It commits the transaction and returns the new user's public fields with HTTP `201`.

```javascript
await fetch("/api/users", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    firstname: "Maya",
    lastname: "Patel",
    emailid: "maya@example.com",
    password: "example-password",
  }),
});
```

## 4. How is input validated?

Pydantic models validate incoming API data. `UserFields` constrains name lengths, trims names, and uses `EmailStr` to validate email addresses. `UserCreate` requires a password between 8 and 128 characters. Invalid request data is rejected by FastAPI before the route writes to the database.

## 5. How does the application prevent SQL injection?

Queries pass user-provided values separately as parameters to MySQL Connector, using `%s` placeholders. For example:

```python
cursor.execute(
    "DELETE FROM users WHERE id = %s",
    (user_id,),
)
```

The values are not assembled into SQL by string concatenation.

## 6. How are passwords handled?

The app creates a random 16-byte salt for each password and derives a PBKDF2-HMAC-SHA256 hash with 310,000 iterations. Only the salt and derived hash are stored; API responses exclude the password column. There is no login or password-verification route in this project.

## 7. How does the update form handle an unchanged password?

When editing, the frontend leaves the password input optional and sends no password if it is blank. The `UserUpdate` model also converts an empty string to `None`. The route updates only the name and email in that case, so the stored password hash remains unchanged.

## 8. What happens when an email address is already in use?

The database's unique constraint on `emailid` is the final integrity check. The API catches MySQL's `IntegrityError` and responds with HTTP `409 Conflict` and a readable error message. This also covers concurrent requests that might pass frontend checks.

## 9. How are database connections managed?

`get_db_connection` creates a MySQL connection from environment variables and yields it as a FastAPI dependency. Its `finally` block closes the connection after the request, including when route handling raises an exception.

## 10. What do the API response models do?

`UserResponse` defines the public shape for a user: ID, names, and email. FastAPI uses it as a response model, helping keep responses consistent and ensuring the password hash is not returned.

## 11. Why is CORS configured?

CORS controls which browser origins may call the API. The app and UI normally share the same origin when served by FastAPI, so CORS is not needed for that setup. The middleware allows the two local port-5500 origins to support development with VS Code Live Server.

## 12. How does the frontend update the page?

The page loads users with `GET /api/users`. JavaScript stores the returned list, filters it locally for search, and creates table elements using DOM APIs and `textContent`. After a create, update, or delete request succeeds, the list is fetched again and re-rendered.

## 13. What errors can clients expect?

Malformed or invalid request bodies receive FastAPI validation errors (HTTP `422`). A duplicate email produces `409`; an unknown user ID produces `404`; and a MySQL connection/query error is logged by the application and reported as `503`. The frontend checks `response.ok` and displays returned error details.

## 14. What would you improve before production?

I would add authentication and authorization, rate limits, HTTPS and secure secret management, automated tests, structured operational monitoring, pagination, and deployment configuration. I would also define a migration process and review the password-hashing parameters for the target production environment. The current app is a learning CRUD example, not an authenticated user-account service.
