# Library Management System (LMS)

A small Flask REST API for tracking books, members, and loans. Data is stored
**in memory** (plain Python objects, no database) and is reset every time the
app restarts — this project is meant to run before you've covered databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete books and members, and check
books in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Books | `/ui/books` |
| Members | `/ui/members` |
| Loans | `/ui/loans` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Book**: `id, title, author, isbn, total_copies, available_copies`
- **Member**: `id, name, email, membership_date`
- **Loan**: `id, book_id, member_id, loan_date, due_date, return_date`
- **Reservation**: `id, book_id, member_id, reservation_date, fulfilled`

Holds form a first-come waiting list per book. When a copy is free, it is
kept for the member at the front of the list: `POST /loans` by anyone else
returns `409`, and the front member's checkout marks their hold `fulfilled`.

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/books` | List all books |
| POST | `/books` | Create a book |
| GET | `/books/<id>` | Get one book |
| PUT | `/books/<id>` | Update a book |
| DELETE | `/books/<id>` | Delete a book |
| GET | `/members` | List all members |
| POST | `/members` | Create a member |
| GET | `/members/<id>` | Get one member |
| PUT | `/members/<id>` | Update a member |
| DELETE | `/members/<id>` | Delete a member |
| POST | `/loans` | Check out a book (`book_id`, `member_id`) |
| POST | `/loans/<id>/remind` | Send an overdue reminder to the borrower; returns `notification_sent` |
| PUT | `/loans/<id>/return` | Return a loaned book |
| GET | `/loans/overdue?member_id=` | List overdue loans |
| GET | `/loans?member_id=&book_id=` | Look up loans |
| POST | `/reservations` | Place a hold (`book_id`, `member_id`); rejects a second active hold by the same member |
| GET | `/reservations?book_id=&member_id=` | List holds, oldest first |
| GET | `/reservations/<id>/position` | A hold's place in the book's waiting list (`position`, `queue_length`) |

## Tests

```bash
pytest
```

The E2E tests are skipped when no server is running on port 5000.

## Docker

**Prerequisites:** Python 3.11+, and Docker Desktop, OrbStack or Docker Engine
(check with `docker --version`). Run these from `library-management/`:

```bash
docker build -t cisc327-a4 .
docker run --rm -p 5000:5000 cisc327-a4
```

The app is exposed on port **5000** at `http://127.0.0.1:5000`. Press `Ctrl+C`
to stop it, or find and stop the container from another terminal:

```bash
docker ps
docker stop <container-id>
```

Data is kept **in memory** and does not persist: all books, members and loans
are lost when the container stops.

On macOS, AirPlay Receiver may already use port 5000. If so, turn it off in
System Settings > General > AirDrop & Handoff, or use another port as below.

## End-to-End Tests (Playwright)

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

Start the app (`python run.py` or the Docker container, not both), then in a
second terminal run:

```bash
python -m pytest tests/e2e -v --headed
```

To test a server on another port, set `E2E_BASE_URL`, e.g.
`E2E_BASE_URL=http://127.0.0.1:5001 python -m pytest tests/e2e -v --headed`.
