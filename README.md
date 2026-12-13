# 🎟 TicketHub: Event Ticket Booking System

A full-stack event ticket booking app built test-first for the Incubyte TDD kata. Users browse, search, book and cancel tickets. Administrators manage events and seats.

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite (file-based), JWT (PyJWT), passlib/bcrypt
- **Frontend:** React (Vite), React Router, Tailwind CSS
- **Tests:** pytest + FastAPI TestClient, 71 tests, 98% coverage
- **CI:** GitHub Actions (backend tests, frontend lint and build)

## Run it locally

Requirements: Python 3.11+, Node 22.12+.

### Backend (http://localhost:8000, API docs at `/docs`)

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app.seed_admin          # creates the admin account
uvicorn --factory app.main:create_app --reload
```

### Frontend (http://localhost:5173)

```bash
cd frontend
npm ci
npm run dev
```

### Tests

```bash
cd backend
pytest --cov=app --cov-report=term-missing
```

Tests use their own SQLite file in a temporary directory, recreated for every test, through the `create_app(database_url)` factory. The development database is never touched.

## Admin account

Created by `python -m app.seed_admin` (safe to run repeatedly):

| Email | Password |
|---|---|
| `admin@example.com` | `Admin@12345` |

These are development defaults. Override them with the `ADMIN_EMAIL` and `ADMIN_PASSWORD` environment variables.

## Configuration

| Variable | Default |
|---|---|
| `DATABASE_URL` | `sqlite:///./tickets.db` |
| `SECRET_KEY` | development placeholder; **set a long random value in any real deployment** |
| `TOKEN_EXPIRE_MINUTES` | `720` |
| `CORS_ORIGINS` | the Vite dev server on port 5173 |
| `BCRYPT_ROUNDS` | `12` |
| `VITE_API_URL` (frontend) | `http://localhost:8000` |

## API

| Method and path | Access | Purpose |
|---|---|---|
| `POST /api/auth/register`, `POST /api/auth/login` | public | Register, get a JWT |
| `GET /api/auth/me` | user | Current user |
| `GET /api/events` | user | Upcoming events |
| `GET /api/events/search` | user | Filter by `name`, `venue`, `category`, `date_from`, `date_to`, `price_min`, `price_max` |
| `POST /api/events`, `PUT /api/events/{id}`, `DELETE /api/events/{id}` | admin | Manage events |
| `POST /api/events/{id}/add-seats` | admin | `{"seats": n}` |
| `POST /api/events/{id}/book` | user | `{"tickets": n}` |
| `GET /api/bookings/me` | user | Own bookings |
| `POST /api/bookings/{id}/cancel` | owner | Cancel and release seats |

## Design

```
backend/app/
  routers/    HTTP only: parse the request, call a service
  services/   business rules
  models.py   tables        schemas.py  request and response validation
  errors.py   domain errors mapped to HTTP status codes
  core/       configuration, password hashing, JWT
frontend/src/
  api.js      the only place that calls the backend
  context/    session      components/  pages/
```

Decisions worth knowing:

- **No overselling.** Seats are checked and decremented in a single SQL `UPDATE`. Cancellation uses a conditional update so seats are returned only once.
- **Invalid input returns 400** with a readable `detail` message. Ticket and seat counts are strict integers (`1.5`, `"2"` and `true` are rejected).
- **Event codes are case-insensitive** (stored upper-case) and enforced by a database unique constraint.
- **Times** are stored as UTC and shown in the viewer's timezone. A timestamp without an offset is read as UTC.
- **Events with bookings cannot be deleted** (409), so booking history is never lost.
- **Search includes past events**, which lets administrators find and manage them. `GET /api/events` returns upcoming ones only.

## Screenshots

_Add the images to `docs/screenshots/` with these names._

| | |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Events](docs/screenshots/home.png) |
| ![My bookings](docs/screenshots/bookings.png) | ![Admin](docs/screenshots/admin.png) |
| ![Mobile](docs/screenshots/mobile.png) | |

## Test report

```
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.2.0, pluggy-1.7.0
rootdir: ./backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 71 items

tests/test_add_seats.py::test_admin_can_add_seats PASSED                 [  1%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[0] PASSED [  2%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[-10] PASSED [  4%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[2.5] PASSED [  5%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[5] PASSED [  7%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[None] PASSED [  8%]
tests/test_add_seats.py::test_non_admin_cannot_add_seats PASSED          [  9%]
tests/test_add_seats.py::test_adding_seats_to_a_missing_event_returns_404 PASSED [ 11%]
tests/test_add_seats.py::test_add_seats_requires_authentication PASSED   [ 12%]
tests/test_auth.py::test_register_creates_a_non_admin_user_without_exposing_the_password PASSED [ 14%]
tests/test_auth.py::test_register_ignores_an_attempt_to_self_assign_admin PASSED [ 15%]
tests/test_auth.py::test_register_rejects_a_duplicate_email_regardless_of_case PASSED [ 16%]
tests/test_auth.py::test_register_rejects_an_invalid_email PASSED        [ 18%]
tests/test_auth.py::test_register_rejects_a_short_password PASSED        [ 19%]
tests/test_auth.py::test_login_returns_a_bearer_token PASSED             [ 21%]
tests/test_auth.py::test_login_rejects_a_wrong_password PASSED           [ 22%]
tests/test_auth.py::test_login_rejects_an_unknown_email PASSED           [ 23%]
tests/test_auth.py::test_me_returns_the_logged_in_user PASSED            [ 25%]
tests/test_auth.py::test_me_requires_a_valid_token PASSED                [ 26%]
tests/test_booking.py::test_booking_stores_a_record_and_reduces_seats PASSED [ 28%]
tests/test_booking.py::test_all_remaining_seats_can_be_booked PASSED     [ 29%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[0] PASSED [ 30%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[-1] PASSED [ 32%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[1.5] PASSED [ 33%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[2.0] PASSED [ 35%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[2] PASSED [ 36%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[True] PASSED [ 38%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[None] PASSED [ 39%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[11] PASSED [ 40%]
tests/test_booking.py::test_past_events_cannot_be_booked PASSED          [ 42%]
tests/test_booking.py::test_booking_a_missing_event_returns_404 PASSED   [ 43%]
tests/test_booking.py::test_booking_requires_authentication PASSED       [ 45%]
tests/test_booking.py::test_total_price_is_fixed_at_booking_time PASSED  [ 46%]
tests/test_booking.py::test_users_only_see_their_own_bookings_with_event_details PASSED [ 47%]
tests/test_booking.py::test_an_event_with_bookings_cannot_be_deleted PASSED [ 49%]
tests/test_cancel.py::test_owner_can_cancel_and_the_seats_are_returned PASSED [ 50%]
tests/test_cancel.py::test_only_the_owner_can_cancel PASSED              [ 52%]
tests/test_cancel.py::test_a_booking_cannot_be_cancelled_twice PASSED    [ 53%]
tests/test_cancel.py::test_cannot_cancel_after_the_event_has_started PASSED [ 54%]
tests/test_cancel.py::test_cancelling_a_missing_booking_returns_404 PASSED [ 56%]
tests/test_cancel.py::test_cancel_requires_authentication PASSED         [ 57%]
tests/test_event_code.py::test_creating_an_event_with_an_existing_code_is_rejected PASSED [ 59%]
tests/test_event_code.py::test_event_codes_are_unique_regardless_of_case_and_spacing PASSED [ 60%]
tests/test_event_code.py::test_updating_to_another_events_code_is_rejected_and_changes_nothing PASSED [ 61%]
tests/test_event_code.py::test_an_event_can_keep_its_own_code_when_updated PASSED [ 63%]
tests/test_events.py::test_admin_can_create_an_event PASSED              [ 64%]
tests/test_events.py::test_listing_returns_only_upcoming_events_soonest_first PASSED [ 66%]
tests/test_events.py::test_admin_can_update_an_event PASSED              [ 67%]
tests/test_events.py::test_admin_can_delete_an_event PASSED              [ 69%]
tests/test_events.py::test_updating_or_deleting_a_missing_event_returns_404 PASSED [ 70%]
tests/test_events.py::test_non_admin_cannot_manage_events PASSED         [ 71%]
tests/test_events.py::test_event_endpoints_require_authentication PASSED [ 73%]
tests/test_events.py::test_event_fields_are_validated PASSED             [ 74%]
tests/test_health.py::test_health_check_responds_ok PASSED               [ 76%]
tests/test_search.py::test_search_filters[params0-expected0] PASSED      [ 77%]
tests/test_search.py::test_search_filters[params1-expected1] PASSED      [ 78%]
tests/test_search.py::test_search_filters[params2-expected2] PASSED      [ 80%]
tests/test_search.py::test_search_filters[params3-expected3] PASSED      [ 81%]
tests/test_search.py::test_search_filters[params4-expected4] PASSED      [ 83%]
tests/test_search.py::test_search_filters[params5-expected5] PASSED      [ 84%]
tests/test_search.py::test_search_filters[params6-expected6] PASSED      [ 85%]
tests/test_search.py::test_search_filters[params7-expected7] PASSED      [ 87%]
tests/test_search.py::test_search_filters[params8-expected8] PASSED      [ 88%]
tests/test_search.py::test_search_filters[params9-expected9] PASSED      [ 90%]
tests/test_search.py::test_search_filters[params10-expected10] PASSED    [ 91%]
tests/test_search.py::test_search_treats_wildcard_characters_literally PASSED [ 92%]
tests/test_search.py::test_search_includes_past_events PASSED            [ 94%]
tests/test_search.py::test_search_rejects_malformed_dates_and_categories PASSED [ 95%]
tests/test_search.py::test_search_requires_authentication PASSED         [ 97%]
tests/test_seed_admin.py::test_seeding_creates_an_admin_who_can_log_in PASSED [ 98%]
tests/test_seed_admin.py::test_seeding_is_idempotent_and_promotes_an_existing_user PASSED [100%]

=============================== warnings summary ===============================
venv/lib/python3.13/site-packages/fastapi/testclient.py:1
  venv/lib/python3.13/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================================ tests coverage ================================
_______________ coverage: platform linux, python 3.13.18-final-0 _______________

Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
app/__init__.py                       0      0   100%
app/clock.py                          9      0   100%
app/core/__init__.py                  0      0   100%
app/core/config.py                    6      0   100%
app/core/security.py                 19      0   100%
app/database.py                      14      0   100%
app/dependencies.py                  18      0   100%
app/errors.py                        24      0   100%
app/main.py                          24      0   100%
app/models.py                        43      0   100%
app/routers/__init__.py               0      0   100%
app/routers/auth.py                  19      0   100%
app/routers/bookings.py              17      0   100%
app/routers/events.py                27      0   100%
app/schemas.py                       65      0   100%
app/seed_admin.py                    23      7    70%   28-33, 37
app/services/__init__.py              0      0   100%
app/services/auth_service.py         22      0   100%
app/services/booking_service.py      44      2    95%   64-65
app/services/event_service.py        48      0   100%
---------------------------------------------------------------
TOTAL                               422      9    98%
======================== 71 passed, 1 warning in 4.82s =========================
```

## My AI Usage

> **DRAFT: review and rewrite in your own words before submitting.**

### Tools

Claude (Anthropic), model Claude Sonnet 5.5, in the Claude desktop app, with a sandboxed shell for running code. The chat history is in [`prompts/`](prompts/).

### How I used it

- I wrote the specification: stack, endpoints, business rules, TDD workflow and order of work.
- Claude found the assessment email and read the brief to compare it with my specification.
- Claude wrote the tests, the backend, the frontend, the CI workflow and this README, and made the commits. It ran pytest at each red and green step.
- Claude checked the running app with a Playwright script covering the admin and user flows. That script is not part of the repository.
- Every commit carries a `Co-authored-by: Claude` trailer.

_[Add what you reviewed, ran, changed or rejected yourself.]_

### Reflection (draft)

AI made this much faster: most of the work became specifying behaviour precisely and checking the result, not typing code. Writing the business rules as a list up front paid off, because each one mapped directly to a group of tests.

The risk is accepting code I cannot explain. The parts I want to be able to defend are the atomic seat update, the strict integer validation, how JWT authentication flows through FastAPI dependencies, and why events with bookings cannot be deleted.

_[Your own view: what surprised you, what you would do differently, what you learned.]_
