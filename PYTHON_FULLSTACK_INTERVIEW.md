# Common Python and Full-Stack Interview Questions

These are concise review answers for common interview topics. Use examples from your own work when answering aloud.

## Python

### 1. What is the difference between a list and a tuple?

A list is mutable, so items can be added, removed, or replaced. A tuple is immutable after creation. Use a list for a changing collection and a tuple for a fixed grouping of values.

### 2. What is a dictionary?

A dictionary stores key-value pairs. Keys are unique and hashable, and values are looked up by key. It is useful for representing records, configuration, and indexes.

### 3. What is the difference between `==` and `is`?

`==` compares values for equality. `is` checks whether two references point to the same object. Use `is None` for a `None` check; do not use `is` as a general value comparison.

### 4. What are mutable and immutable objects?

Mutable objects can be changed in place (for example, lists and dictionaries). Immutable objects cannot be changed after creation (for example, strings, integers, and tuples). This difference matters when objects are shared or used as dictionary keys.

### 5. What is a list comprehension?

A compact expression for building a list from an iterable, optionally filtering values:

```python
even_squares = [number * number for number in numbers if number % 2 == 0]
```

Use a regular loop when it makes complicated logic easier to read.

### 6. What is a generator?

A generator yields values lazily, one at a time, instead of building the entire result in memory. Generator functions use `yield`; generator expressions use parentheses.

### 7. What are `*args` and `**kwargs`?

`*args` collects extra positional arguments into a tuple. `**kwargs` collects extra keyword arguments into a dictionary. They are useful for flexible APIs, but explicit parameters are often clearer.

### 8. Why use a virtual environment?

A virtual environment isolates a project's installed packages from other projects and the system Python. This makes development and dependency installation more reproducible.

### 9. What is a decorator?

A decorator wraps a function or class to add or alter behavior without changing its main implementation. It is commonly used for logging, authorization, caching, and framework route registration.

### 10. How should exceptions be handled?

Catch exceptions where the application can take a meaningful action, handle expected error types specifically, and preserve useful context when re-raising. Avoid broad catches that hide failures.

### 11. What is the difference between a module and a package?

A module is a Python file that can be imported. A package groups related modules under a package namespace, commonly in a directory with an `__init__.py` file (namespace packages can also exist without one).

### 12. What is a context manager?

A context manager manages setup and cleanup around a block of code. The `with` statement calls its enter/exit behavior, which is useful for files, locks, and database resources.

## Full-Stack Development

### 1. What does full-stack development mean?

It involves building and connecting the user-facing frontend, backend application/API, and data layer. A full-stack developer should understand how data and errors move between these layers.

### 2. What is a REST API?

A REST-style API exposes resources through URLs and uses HTTP methods to express operations. This project uses `GET` to list users, `POST` to create, `PUT` to update, and `DELETE` to remove a user.

### 3. What do common HTTP status codes mean?

`200` means a request succeeded; `201` means a resource was created; `204` means it succeeded with no response body; `400` indicates a bad request; `401` unauthenticated; `403` forbidden; `404` not found; `409` conflict; and `500` indicates a server error. This project also uses `422` for validation errors and `503` for database failures.

### 4. What is the difference between authentication and authorization?

Authentication establishes who the requester is. Authorization determines what that requester is allowed to do. A production account system needs both; this sample CRUD app implements neither.

### 5. What is CORS?

Cross-Origin Resource Sharing is a browser-enforced mechanism that controls whether a page from one origin can make requests to another. The server opts into specific origins, methods, and headers through response headers.

### 6. What is the difference between client-side and server-side validation?

Client-side validation improves usability and gives quick feedback, but users can bypass it. Server-side validation is essential because the server must treat all incoming data as untrusted. Important rules should be enforced on the server and, where appropriate, also reflected in the UI.

### 7. What is a database index?

An index is a data structure that can speed up reads and lookups, at the cost of storage and additional work on inserts and updates. The unique email constraint in this project also creates a uniqueness-enforcing index.

### 8. What is a database transaction?

A transaction groups database operations so they can be committed together or rolled back if the operation fails. This project commits successful create, update, and delete operations.

### 9. What is the difference between `PUT` and `PATCH`?

`PUT` is generally used to replace a resource representation; `PATCH` applies a partial update. This app uses `PUT` with the user's editable name and email fields, while treating an omitted password as unchanged.

### 10. How should an application protect secrets?

Keep credentials outside source code, load them from a protected environment or secret manager, restrict access, and rotate them when exposed. Do not commit `.env` files or log passwords and tokens.

### 11. What is responsive web design?

Responsive design adapts layouts to different viewport sizes using flexible dimensions, media queries, and accessible controls. This project's stylesheet uses CSS grid and breakpoints to change the layout for smaller screens.

### 12. How would you test a full-stack application?

Test validation and business logic at the unit level; test API routes and database behavior with integration tests; and test critical user workflows in a browser. Include both successful cases and failures such as invalid input, duplicate records, and missing IDs.

### 13. What is pagination and why use it?

Pagination returns a bounded portion of a larger result set instead of loading every record at once. It reduces response size and database/client work as data grows. This sample currently returns all users and would benefit from pagination at larger scale.

### 14. How would you deploy a web application?

Configure production dependencies and secrets, run behind a production-capable ASGI server and HTTPS reverse proxy, provision and secure the database, apply schema migrations, and add logging, health checks, backups, and monitoring. Avoid development options such as auto-reload in production.
