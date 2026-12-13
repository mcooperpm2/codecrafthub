# CodeCraftHub

**Your Learning Management Platform**

CodeCraftHub is a beginner-friendly, full-stack course-tracking application designed for learning REST API fundamentals, frontend development, and API integration. It provides a responsive dashboard for managing courses and a Python Flask REST API that persists course data in a JSON file.

This project is intended for local, single-user learning and experimentation, not production deployment.

## Project Overview

The project was developed in two parts:

- **Part 1:** Python Flask backend with RESTful CRUD endpoints, request validation, structured error responses, and persistent JSON storage.
- **Part 2:** A standalone HTML, CSS, and JavaScript dashboard initially generated using Bolt.new, then integrated with the existing backend, refined, and tested locally in Visual Studio Code.

Users can create courses, view their course list, edit course details and progress, and remove courses after confirming deletion. Data remains available across browser refreshes and backend restarts.

## Features

### Frontend dashboard

- Single `index.html` file with embedded CSS and vanilla JavaScript; no frontend frameworks or build tools required.
- Responsive purple/amber interface with a desktop table and mobile card-style course listing.
- Add Course form, edit modal, and delete confirmation modal with Cancel and Remove actions.
- Read-only course IDs and creation dates, editable course names, descriptions, target dates, and statuses.
- Fetch API integration with all four CRUD operations.
- Required-field validation, loading indicators, success and error notifications, and an empty course list message.
- Structured backend error message handling and calendar-date formatting that avoids timezone-related date shifts.
- Notifications that distinguish a successful change from a subsequent failure to refresh the course list.

### Backend API

- RESTful endpoints for creating, listing, retrieving, updating, and deleting courses.
- Partial updates using `PUT`.
- JSON request and response bodies, consistent JSON errors, and appropriate HTTP status codes.
- Automatically generated numeric course IDs and UTC creation timestamps.
- Required-field, date, status, and length validation; protection for system-generated fields.
- Automatic creation of `courses.json` when needed, persistent storage, and atomic file writes.
- CORS configuration restricted to the local dashboard origins.

## Technology Stack

| Component | Technology |
| --- | --- |
| Backend | Python 3.11+, Flask 3.0.0, Werkzeug 3.0.1 |
| API integration | REST, HTTP, JSON, JavaScript Fetch API |
| Cross-origin requests | Flask-CORS 6.0.5 |
| Frontend | HTML5, CSS3, vanilla JavaScript |
| Storage | Local JSON file (`courses.json`) |
| Development environment | Visual Studio Code, Live Server |
| AI-assisted frontend generation | Bolt.new |
| Version control | Git and GitHub |

## Application Architecture

```text
Browser / CodeCraftHub Dashboard
index.html — Live Server (port 5500)
              |
              | GET / POST / PUT / DELETE (HTTP + JSON)
              | Flask-CORS allows the local frontend origin
              v
Python Flask REST API
app.py — localhost:5000
              |
              | Read / write
              v
courses.json — Persistent file storage
```

Both the frontend server and backend server must be running to use the dashboard. The frontend does not use browser local storage as a substitute for the API.

## Project Structure

```text
codecrafthub/
├── .gitignore          # Git exclusion rules
├── app.py              # Flask REST API and storage logic
├── index.html          # Complete frontend dashboard
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation
├── courses.json        # Generated local course data (ignored by Git)
└── .venv/              # Local Python environment (ignored by Git)
```

`courses.json` is stored in the same directory as `app.py` and is created automatically when the API first accesses storage. The virtual environment and course data are local files, not files that need to be downloaded from the repository.

## Requirements

- Python 3.11 or newer, with `pip` available.
- Git, if cloning the repository.
- Visual Studio Code with the **Live Server** extension by Ritwick Dey (`ritwickdey.LiveServer`).
- A modern web browser such as Google Chrome.
- Optional: curl, Postman, or Insomnia for direct API testing.

Check your Python installation:

```bash
python --version
```

On systems where Python is available as `python3`, use `python3 --version` instead.

## Installation

### 1. Clone and open the project

```bash
git clone https://github.com/mcooperpm2/codecrafthub.git
cd codecrafthub
```

Open the project folder in VS Code. If you already have the project locally, open the existing directory instead of cloning it again.

### 2. Create a virtual environment (first-time setup only)

Windows PowerShell or Command Prompt:

```powershell
python -m venv .venv
```

macOS or Linux:

```bash
python3 -m venv .venv
```

If `.venv` already exists and is working, reuse it rather than creating another environment.

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

macOS or Linux:

```bash
source .venv/bin/activate
```

The terminal prompt should display `(.venv)`.

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

The `requirements.txt` file contains:

```text
Flask==3.0.0
Werkzeug==3.0.1
Flask-Cors==6.0.5
```

Verify installation:

```bash
python -m pip list
```

## Running the Application

### 1. Start the Flask backend

From the project directory, with the virtual environment activated:

```bash
python app.py
```

Flask listens at `http://127.0.0.1:5000`. Leave this terminal running.

Verify the API by opening <http://localhost:5000/api/courses> in a browser. A new project with no stored courses returns the following JSON array:

```json
[]
```

### 2. Start the frontend

In VS Code, install Live Server if needed. Search for `ritwickdey.LiveServer` in Extensions. Right-click `index.html` in the Explorer and select **Open with Live Server**.

Open the dashboard at <http://127.0.0.1:5500/index.html>.

The frontend is configured to call `http://localhost:5000/api/courses`. Use port 5500 for Live Server unless you also update the allowed CORS origins in `app.py`.

### 3. Use the dashboard

1. Enter a course name, description, target date, and status.
2. Select **Add Course** to create the course.
3. View the course in **My Courses**.
4. Select **Edit** to update course information or its status, then save the changes.
5. Select **Remove** to open the confirmation modal. Select **Cancel** to preserve the course, or **Remove** to delete it.

To stop the backend, press `Ctrl+C` in its terminal. To stop the frontend, use the Live Server port indicator in the VS Code status bar or the Stop Live Server command. Both can be restarted without recreating the virtual environment.

## API Documentation

Base URL: `http://localhost:5000/api`

### Endpoints

| Method | Endpoint | Successful response | Purpose |
| --- | --- | --- | --- |
| POST | `/api/courses` | `201 Created` | Create a course; returns the created object |
| GET | `/api/courses` | `200 OK` | List all courses; returns a JSON array |
| GET | `/api/courses/{id}` | `200 OK` | Retrieve one course; returns a JSON object |
| PUT | `/api/courses/{id}` | `200 OK` | Partially update a course; returns the updated object |
| DELETE | `/api/courses/{id}` | `204 No Content` | Delete a course; returns no response body |

Replace `{id}` with an existing course ID. The dashboard uses the list, create, update, and delete endpoints; the individual-course GET endpoint is also available for direct API use.

### Course fields

| Field | Type | Required on create | Description |
| --- | --- | --- | --- |
| `id` | Integer | Server-generated | Read-only positive course identifier |
| `name` | String | Yes | Non-empty course name; maximum 200 characters after trimming |
| `description` | String | Yes | Non-empty description; maximum 5,000 characters after trimming |
| `target_date` | String | Yes | Valid calendar date in `YYYY-MM-DD` format |
| `status` | String | Yes | `Not Started`, `In Progress`, or `Completed` |
| `created_at` | String | Server-generated | Read-only UTC creation timestamp in ISO 8601 format |

Example stored course (illustrative ID and timestamp):

```json
{
  "id": 1,
  "name": "Python Basics",
  "description": "Learn Python fundamentals including variables, loops, functions, and REST API development.",
  "target_date": "2027-01-31",
  "status": "Not Started",
  "created_at": "2026-12-12T23:41:29Z"
}
```

The GET collection endpoint returns an array of objects with this structure, or `[]` when empty. POST and PUT requests require `Content-Type: application/json`. Clients must not provide or modify `id` or `created_at`.

IDs are generated from the highest currently stored positive ID plus one. An ID may be reused after deletion, so it is not a permanent historical identifier.

### Direct API examples — Windows PowerShell

Keep Flask running in its existing terminal and open a separate PowerShell terminal for these commands. They create and remove a disposable test course, using its actual generated ID rather than assuming that the ID is 1.

**Create a course — POST**

```powershell
$api = 'http://localhost:5000/api/courses'
$body = @{
    name = 'API Testing Course'
    description = 'Learn HTTP methods and status codes.'
    target_date = '2027-01-31'
    status = 'Not Started'
} | ConvertTo-Json

$course = Invoke-RestMethod -Uri $api -Method Post -ContentType 'application/json' -Body $body
$id = $course.id
$course
```

Expected HTTP status: `201 Created`.

**Read all courses and retrieve one course — GET**

```powershell
Invoke-RestMethod -Uri $api -Method Get
Invoke-RestMethod -Uri "$api/$id" -Method Get
```

Expected HTTP status: `200 OK` for each request.

**Update a course — PUT**

```powershell
$update = @{ status = 'In Progress' } | ConvertTo-Json
Invoke-RestMethod -Uri "$api/$id" -Method Put -ContentType 'application/json' -Body $update
```

Expected HTTP status: `200 OK`. Only the supplied fields are changed. The server preserves the course ID, creation timestamp, and omitted editable fields.

**Delete a course — DELETE**

```powershell
Invoke-RestMethod -Uri "$api/$id" -Method Delete
```

Expected HTTP status: `204 No Content`. The empty response is intentional. Retrieving that course immediately afterward should return `404 Not Found`.

To inspect response headers and status codes directly on Windows, use `curl.exe`, for example:

```powershell
curl.exe -i http://localhost:5000/api/courses
```

On macOS or Linux, the equivalent command is `curl -i http://localhost:5000/api/courses`. The original Part 1 API workflows can also be reproduced using Postman or Insomnia with the endpoint table and JSON bodies above.

## Validation and Error Handling

The backend requires a non-empty JSON object, rejects unknown and protected fields, and validates all required fields on creation. Partial updates must contain at least one editable field. Names and descriptions cannot consist only of whitespace. Dates must be valid calendar dates in `YYYY-MM-DD` format; dates such as `2026-02-30` are rejected. Status values must match one of the three allowed values exactly.

The dashboard validates required inputs before submitting and displays descriptive backend errors when a request is rejected. For example, a course name exceeding 200 characters returns:

```json
{
  "error": {
    "code": "validation_error",
    "message": "name must not exceed 200 characters."
  }
}
```

| HTTP status | Meaning |
| --- | --- |
| 200 | Request succeeded |
| 201 | Resource was created |
| 204 | Resource deleted successfully; no body |
| 400 | Invalid request or validation error |
| 404 | Course or route not found |
| 405 | HTTP method not allowed |
| 500 | Server or storage error |

## CORS Configuration

Live Server and Flask run on different ports, so the browser treats them as different origins. Flask-CORS permits the dashboard to make cross-origin requests to the API.

The backend is configured with:

```python
from flask_cors import CORS

# Applied after app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://127.0.0.1:5500",
            "http://localhost:5500"
        ]
    }
})
```

The permitted origins are limited to the local frontend. Browser `OPTIONS` requests before certain POST, PUT, and DELETE requests are normal CORS preflight requests. CORS is not authentication or authorization and does not make this application suitable for public deployment.

## Testing and Quality Assurance

### Manual testing results — December 12, 2026

Testing was performed locally using VS Code, Flask, Live Server, and Chrome. API responses were checked against the Flask terminal logs, dashboard behavior, and `courses.json`.

| Test | Observed result |
| --- | --- |
| Frontend/backend communication and CORS | Passed |
| Create course | Passed — HTTP 201 |
| Read course list | Passed — HTTP 200 |
| Update course status | Passed — HTTP 200; changes saved to JSON |
| Delete course | Passed — HTTP 204 in regression testing; dashboard returned to empty state |
| Delete cancellation | Passed — course preserved when Cancel selected |
| Persistent storage after backend restart | Passed — existing course retained |
| Required-field validation | Passed — missing fields highlighted and submission rejected |
| Backend validation | Passed — overlength name rejected with HTTP 400 |
| Nested error message handling | Passed — descriptive backend message displayed |
| Target-date formatting | Passed — January 31, 2027 displayed without a one-day shift |
| Mobile responsiveness | Passed — Chrome device simulation at 390 × 844 |
| Read-only course ID display | Passed — ID shown in final dashboard |
| Final frontend CRUD regression | Passed — dashboard create, read, update, and removal behavior verified |

The final enhanced HTML was also checked with JavaScript syntax validation and simulated API/DOM tests, including handling a successful write followed by a failed list refresh. The latter failure scenario was not reproduced against the live local backend. The full manual persistence, cancellation, and validation tests were performed before the last frontend enhancements; they were not all repeated after that last revision. No automated Python test suite or physical mobile-device testing is claimed.

### Reproduce the tests

- Add a valid course, refresh the dashboard, edit its status, cancel a removal, then confirm removal.
- Leave required fields empty; verify that no course is created.
- Submit a valid course with a name longer than 200 characters; verify the error message and HTTP 400 response.
- Create a course, stop Flask, restart it, and refresh the dashboard. Verify that the course remains.
- In Chrome DevTools, toggle the device toolbar and test at a 390 × 844 viewport. Verify vertical scrolling, readable course cards, and accessible actions and modals.
- For direct API negative tests, submit invalid dates, invalid statuses, missing fields, or protected fields, and retrieve a nonexistent course ID. Expected responses are HTTP 400 for invalid input and HTTP 404 for a missing course.

Automated API tests could be added later using `pytest`. There is no `tests/` directory in the observed project structure and no executed pytest suite is documented here.

## Troubleshooting

| Problem | Resolution |
| --- | --- |
| Python command not found | Check `python --version` or `python3 --version`; verify Python is installed and available on PATH. |
| Flask or Flask-CORS cannot be imported | Activate `.venv` and run `python -m pip install -r requirements.txt`. |
| Connection refused / could not reach server | Start Flask with `python app.py`; verify `http://localhost:5000/api/courses` directly. |
| CORS error in browser console | Check the actual frontend origin against the CORS allowlist in `app.py`, save any necessary changes, and restart Flask. |
| Port 5000 already in use | Stop the conflicting process, or change the backend port and update `API_BASE` in `index.html` and the API URLs used for testing. |
| Live Server uses a different port | Configure Live Server to use port 5500 or add its exact local origin to the backend CORS allowlist, then restart Flask. |
| HTTP 400 | Check JSON syntax, Content-Type, required fields, date format, lengths, status values, and protected fields. |
| HTTP 404 | Check the endpoint path and course ID; the course may already have been deleted. |
| Course data missing | Verify that the expected `app.py` and adjacent `courses.json` are being used. Refresh the browser after checking that the API is responding. |
| Course changes saved but list not refreshed | Reload the dashboard and verify the current API response before repeating the operation. |
| `courses.json` contains invalid JSON | Stop Flask, back up the storage file, and restore a known-good copy or repair the JSON. Do not overwrite important course data without a backup. |

## Storage and Data Safety

Course data is stored in `courses.json`, a JSON array located alongside `app.py`. The application creates the file when needed. A valid empty store is `[]`.

During a save, data is written to a temporary file, flushed and synced, and then atomically replaces the original file. This reduces the risk of partially written JSON. It does not provide transaction isolation or protection against concurrent writes.

The `.gitignore` excludes the local virtual environment, generated course data, temporary files, Python caches, environment secrets, IDE settings, and other local artifacts. Back up `courses.json` separately if the data is important. Corrupted storage should be backed up and inspected rather than automatically discarded.

## Limitations

- Local, single-user learning application; not designed for production deployment.
- No authentication, user accounts, authorization, or database.
- No search, filtering, pagination, categories, audit history, or automatic backup system.
- No multi-user concurrency guarantees or database transactions. Multiple processes should not write to the JSON file simultaneously.
- JSON file storage becomes less efficient as data grows.
- The frontend currently expects a local Flask server at port 5000. Public hosting would require a different deployment and security configuration.

## Learning Suggestions

Try creating courses with different statuses, retrieving individual courses, updating only one field through the API, sending invalid requests, and comparing API responses with `courses.json`. Use Chrome DevTools to inspect Fetch requests and HTTP status codes. Possible future extensions include filtering by status, automated API tests, and database-backed storage.

## AI-Assisted Development

The Part 2 dashboard was initially generated with Bolt.new using the project specifications and the existing Flask API contract. Subsequent development included adapting JSON response handling, configuring CORS, correcting date formatting and structured error messages, improving refresh-failure feedback, and displaying read-only course IDs. The application was then exercised locally through manual CRUD, persistence, validation, and responsive-layout testing.
