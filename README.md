# DevTrack

A local Django API for filing engineering issues and looking them up by ID or status.

## Run locally

From the project root in PowerShell with Python 3.11 or newer, run

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py runserver
```

Use http://127.0.0.1:8000/api/ as the base URL. No migrations are needed. Run one server process because the JSON write lock only coordinates threads within that process.

## API

Send POST bodies as JSON with a unique integer ID per collection. Create a reporter first.

```json
{"id":1,"name":"Sam Lee","email":"sam@example.com","team":"backend"}
```

Use that reporter's ID when filing an issue.

```json
{"id":1,"title":"Login fails","description":"The button ignores taps on iOS","status":"open","priority":"critical","reporter_id":1}
```

| Method | Path | Result |
| --- | --- | --- |
| POST | /api/reporters/ | Create a reporter |
| GET | /api/reporters/ | List all reporters |
| GET | /api/reporters/?id=1 | Get reporter 1 |
| POST | /api/issues/ | Create an issue and return its priority message |
| GET | /api/issues/ | List all issues |
| GET | /api/issues/?id=1 | Get issue 1 |
| GET | /api/issues/?status=open | List issues matching the status |

Statuses are `open`, `in_progress`, `resolved` and `closed`. Priorities are `low`, `medium`, `high` and `critical`. Successful reads return 200 and creates return 201. Invalid input returns 400. A lookup by missing ID returns 404.

## Design

Each issue stores a single `reporter_id` in `issues.json`. This lets many issues refer to one entry in `reporters.json` without copying contact details. The creation response calls `describe()` on the selected issue class so message wording can change without rewriting saved records.

## Postman tests

Import [the collection](DevTrack.postman_collection.json) into Postman and run it in order. It expects empty collections and creates test records. To keep existing data intact, start the server with a fresh directory for each run.

```powershell
$env:DEVTRACK_DATA_DIR = (New-Item -ItemType Directory "$env:TEMP\$(New-Guid)").FullName
.\.venv\Scripts\python manage.py runserver
```

Alternatively, with Node.js installed, run `npx newman run DevTrack.postman_collection.json` in another terminal.

These screenshots show a custom HTML rendering of the Newman JSON results. All 32 assertions passed across 16 requests.

### Critical issue created

![201 response with urgent message](docs/created.png)

### Empty title rejected

![400 response with validation error](docs/invalid.png)
