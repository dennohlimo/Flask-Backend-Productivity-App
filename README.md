# Flask-Backend-Productivity-App

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Data Model](#data-model)
- [Seed Data](#seed-data)
- [Validations](#validations)
- [Local Setup](#local-setup)
- [Running the API](#running-the-api)
- [API Reference](#api-reference)
- [Trying the API in Insomnia](#trying-the-api-in-insomnia)
- [Troubleshooting](#troubleshooting)
- [Known Issues](#known-issues)
- [Potential Improvements](#potential-improvements)
- [License](#license)

## Overview
**Flask-Backend-Productivity-App** is the backend API for a study log. Users create an account, log in and record what they have studied. Each study log has a **topic** and a **summary**, and belongs to one user. Users can only see and change their own logs.

The API is built with **Flask** and **Flask-RESTful**, stores data in a SQLite database through **SQLAlchemy**, hashes passwords with **Bcrypt**, keeps users logged in with **sessions** and checks incoming data with **Marshmallow**.

### Purpose
- Practise session-based authentication
- Practise secure password handling
- Practise linking a resource to its owner with a one-to-many relationship
- Practise building CRUD routes with pagination and status codes
- Practise seeding a database and managing its structure with migrations

## Features
- **Sign up, log in and log out** with session-based authentication
- **Stay logged in** and check the current user with `/me`
- **Create, view, update and delete** your own study logs
- **Pagination** on the list of study logs
- **Protected routes**: you must be logged in, and you cannot reach another user's logs
- **Hashed passwords**: plain passwords are never stored

## Technologies Used

### Language
- **Python 3.12**

### Third-Party Packages
- **Flask**: the web framework
- **Flask-RESTful**: builds the routes as `Resource` classes
- **Flask-SQLAlchemy**: connects Flask to the database and provides the models
- **Flask-Migrate**: creates and updates the database tables
- **Flask-Bcrypt**: hashes and checks passwords
- **Marshmallow**: validates input and turns model objects into JSON
- **Faker**: creates the example data
- **Werkzeug**: the toolkit Flask is built on

The exact versions are listed in the `Pipfile`.

## Project Structure

```
Flask-Backend-Productivity-App/
├── app.py          # the Flask app: login protection and all routes
├── config.py       # the shared db and bcrypt objects
├── models.py       # the User and StudyLog models
├── schemas.py      # the Marshmallow schemas
├── seed.py         # clears the tables and adds example data
├── migrations/     # database migration files
├── instance/       # holds auth.db (created automatically, not committed)
├── Pipfile         # dependencies
├── Pipfile.lock    # locked dependency versions
└── README.md
```

## Data Model

### User (`users` table)
| Field | Type | Description |
|---|---|---|
| `id` | integer | primary key |
| `username` | string | required, unique |
| `email` | string | required, unique |
| `_password_hash` | string | the hashed password, never returned by the API |

### StudyLog (`study_logs` table)
| Field | Type | Description |
|---|---|---|
| `id` | integer | primary key |
| `topic` | string | required |
| `summary` | string | required |
| `user_id` | integer | foreign key to `users` |

### Relationships
- A user has many study logs, and each study log belongs to one user
- Deleting a user through the ORM also deletes their study logs

## Seed Data
`seed.py` deletes all study logs and users, then creates:

- **10 users** with random usernames and emails
- **5 study logs for each user**, 50 in total

It prints the usernames. Every seeded user has the password `password123`.

## Validations

| Field | Rule |
|---|---|
| `username` | required, 3 to 30 characters, unique |
| `email` | required, a valid email address, up to 50 characters, unique |
| `password` | required |
| `topic` | required, 1 to 50 characters |
| `summary` | required, at least 1 character |

The database requires these columns and keeps usernames and emails unique. The other rules are checked by the schemas and routes.

## Local Setup

### Requirements
- Python 3.12
- pipenv
- A terminal

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/dennohlimo/Flask-Backend-Productivity-App
   cd Flask-Backend-Productivity-App
   ```
2. Install the packages:
   ```bash
   pipenv install
   ```
3. Activate the environment:
   ```bash
   pipenv shell
   ```

### Setting Up the Database
Create the tables, then add the example data:
```bash
flask db upgrade
python seed.py
```

If there is no `migrations/` folder, run these before `python seed.py`:
```bash
flask db init
flask db migrate -m "create tables"
flask db upgrade
```

## Running the API
```bash
python app.py
```
or
```bash
flask run --port 5555
```

The API runs at `http://127.0.0.1:5555`. Press `Ctrl+C` to stop it.

## API Reference

Send data as JSON with the header `Content-Type: application/json`.

| Method | Endpoint | Description | Login needed | Success |
|---|---|---|---|---|
| `GET` | `/` or `/home` | Welcome message | No | `200` |
| `POST` | `/signup` | Create an account and log in | No | `201` |
| `POST` | `/login` | Log in | No | `200` |
| `DELETE` | `/logout` | Log out | Yes | `200` |
| `GET` | `/me` | Show the logged-in user | Yes | `200` |
| `GET` | `/study_logs` | List your study logs, paginated | Yes | `200` |
| `POST` | `/study_logs` | Create a study log | Yes | `201` |
| `PATCH` | `/study_logs/<id>` | Update your study log | Yes | `200` |
| `DELETE` | `/study_logs/<id>` | Delete your study log | Yes | `200` |

A protected route returns `401` if you are not logged in:
```json
{ "error": "Unauthorized" }
```

### Sign Up
`POST /signup`
```json
{
  "username": "dennis",
  "email": "dennis@example.com",
  "password": "password123"
}
```
Response `201`:
```json
{
  "id": 11,
  "username": "dennis",
  "email": "dennis@example.com"
}
```

| Status | Meaning |
|---|---|
| `400` | a field is missing or invalid |
| `409` | the username or email is already taken |

### Log In
`POST /login`
```json
{
  "username": "dennis",
  "password": "password123"
}
```
Response `200`:
```json
{
  "message": "Login successful.",
  "user": {
    "id": 11,
    "username": "dennis",
    "email": "dennis@example.com"
  }
}
```

| Status | Meaning |
|---|---|
| `400` | the username or password is missing |
| `401` | the username or password is wrong |

### Current User
`GET /me` returns the logged-in user's `id`, `username` and `email`.

### Log Out
`DELETE /logout`
```json
{ "message": "Successfully logged out" }
```

### List Study Logs
`GET /study_logs?page=1&per_page=2`

| Parameter | Default | Description |
|---|---|---|
| `page` | `1` | which page to return |
| `per_page` | `5` | how many logs per page |

Response `200`:
```json
{
  "page": 1,
  "per_page": 2,
  "total": 5,
  "total_pages": 3,
  "items": [
    { "id": 1, "topic": "Flask sessions", "summary": "Learned how login works", "user_id": 1 },
    { "id": 2, "topic": "Git branches", "summary": "Opened a pull request", "user_id": 1 }
  ]
}
```

A page past the end returns an empty `items` list.

### Create a Study Log
`POST /study_logs`
```json
{
  "topic": "Flask sessions",
  "summary": "Learned how login works"
}
```
Response `201`:
```json
{
  "id": 51,
  "topic": "Flask sessions",
  "summary": "Learned how login works",
  "user_id": 11
}
```
Do not send `user_id`. It comes from your session, and sending it returns `400`.

### Update a Study Log
`PATCH /study_logs/<id>` accepts `topic`, `summary` or both.
```json
{ "topic": "Flask cookies" }
```
Response `200` is the updated study log.

| Status | Meaning |
|---|---|
| `400` | nothing was sent, or a value is invalid |
| `404` | the log does not exist or belongs to another user |

### Delete a Study Log
`DELETE /study_logs/<id>`
```json
{ "message": "Study log deleted" }
```
Returns `404` if the log does not exist or belongs to another user.

## Trying the API in Insomnia
Insomnia saves the session cookie, so log in first. A good order:

1. `POST /signup` returns `201`, and repeating it returns `409`
2. `GET /me` returns your account
3. `POST /study_logs` returns `201`
4. `GET /study_logs?page=1&per_page=2` returns a page of your logs
5. `PATCH /study_logs/<id>` and `DELETE /study_logs/<id>` return `200`
6. `DELETE /logout`, then `GET /study_logs` returns `401`
7. Log in as another user and try to change the first user's log: it returns `404`

## Troubleshooting
- **`no such table`**: run `flask db upgrade`, then `python seed.py`
- **`401` on a URL you expect to work**: check the spelling and the trailing slash. Unknown URLs also return `401` when you are not logged in
- **`ModuleNotFoundError`**: run `pipenv install`, then `pipenv shell`

## Known Issues
- The secret key is written in `app.py`, so this app is for local development only
- Debug mode is on when running `python app.py`
- Usernames and emails are case-sensitive
- A password longer than 72 bytes causes a `500` error
- Study logs are not explicitly sorted, so their order across pages is not guaranteed
- There are no automated tests yet

## Potential Improvements
- Read the secret key from an environment variable
- Sort study logs, for example newest first
- Add a date to each study log
- Add search by topic
- Add `pytest` tests

## License

MIT License

Copyright (c) 2026 dennohlimo

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
