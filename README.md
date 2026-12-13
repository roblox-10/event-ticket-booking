# TicketHub: Event Ticket Booking System

A full-stack app for browsing events and booking tickets, built for the Incubyte TDD kata.

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite, JWT
- **Frontend:** React, Vite, Tailwind CSS
- **Tests:** pytest (API), Vitest (UI rules)

## Features
- Register and log in with token-based authentication
- List and search upcoming events by name, venue, category, date range and price
- Book tickets, view your bookings and cancel them before the event starts
- Admins can add, update and delete events, and add seats

## Run locally
Needs Python 3.12 and Node.js 18 or newer. Commands are for Windows PowerShell.
On macOS or Linux use `.venv/bin/python` instead of `.venv\Scripts\python`.

### Backend
```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m app.create_admin admin@example.com Admin123!
.venv\Scripts\python -m uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

Optional: set the `SECRET_KEY` environment variable so logins survive a restart.
The admin password above is only an example.

### Frontend (in a second terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## Tests
```powershell
cd backend; .venv\Scripts\python -m pytest
cd ../frontend; npm test
```
Results are in [TEST_REPORT.md](TEST_REPORT.md).

## API
| Method | Path | Access |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | Public |
| GET | `/api/auth/me` | Logged in |
| GET | `/api/events`, `/api/events/search` | Logged in |
| POST | `/api/events` | Admin |
| PUT, DELETE | `/api/events/{id}` | Admin |
| POST | `/api/events/{id}/book` | Logged in |
| POST | `/api/events/{id}/add-seats` | Admin |
| GET | `/api/bookings/me` | Logged in |
| POST | `/api/bookings/{id}/cancel` | Booking owner |

## Design decisions
- **No overselling:** seats are checked and reduced in a single `UPDATE` statement.
- **Money:** stored as whole paise to avoid floating point rounding.
- **Time:** stored in UTC and shown in the viewer's local time.
- **Admins:** public registration only creates normal users.
- **Deleting events:** an event with bookings cannot be deleted, so booking records are kept.

## Screenshots
| Login | Events |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Events](docs/screenshots/events.png) |

| My bookings | Admin |
|---|---|
| ![My bookings](docs/screenshots/my-bookings.png) | ![Admin](docs/screenshots/admin.png) |

<img src="docs/screenshots/mobile.png" alt="Mobile view" width="300">

## My AI Usage

### Tool
Claude (Anthropic), used as a chat and coding agent.

### How I used it
- Claude read the assessment and proposed the stack and plan.
- Claude wrote the backend and frontend code, the tests and this README.
- Claude ran the Red-Green cycles in its own workspace and prepared the commits,
  which I pulled into my repository. The screenshots come from its automated browser run.
- I set up the repository, ran the backend tests on my machine and pushed the code.

Every commit made with AI help lists Claude as co-author. The chat history is in `prompts/`.

### Reflection
_TODO (write in your own words): ### Reflection

AI helped me complete the project faster by assisting with the backend and frontend development, writing test cases, and resolving errors. Initially, I faced challenges with Git installation, Python version compatibility, and connecting the frontend with the backend. Through this process, I learned about Test-Driven Development (TDD), the Red-Green testing cycle, and working with FastAPI, React, and MongoDB. I also understood the importance of reviewing and testing AI-generated code. In future projects, I would like to independently handle project planning, implementation, and debugging while using AI mainly for guidance.

