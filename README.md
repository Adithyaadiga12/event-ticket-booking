# 🎟 TicketHub: Event Ticket Booking System

A full-stack event ticket booking app built test-first for the Incubyte TDD kata. Users browse, search, book and cancel tickets. Administrators manage events and seats.

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite (file-based), JWT (PyJWT), passlib/bcrypt
- **Frontend:** React (Vite), React Router, Tailwind CSS
- **Tests:** pytest + FastAPI TestClient, 90 tests, 98% coverage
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

Running the script against an email that is already registered makes it an admin **and resets its password**, so nobody can claim the admin address first. These are development defaults. Override them with the `ADMIN_EMAIL` and `ADMIN_PASSWORD` environment variables.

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
- **Extreme input is rejected**, not truncated or crashed on: huge ids and counts, prices with more than two decimals, inverted search ranges, passwords over 72 bytes.
- **Invalid input returns 400** with a readable `detail` message. Ticket and seat counts are strict integers (`1.5`, `"2"` and `true` are rejected).
- **Event codes are case-insensitive** (stored upper-case) and enforced by a database unique constraint.
- **Times** are stored as UTC and shown in the viewer's timezone. A timestamp without an offset is read as UTC.
- **Events with bookings cannot be deleted** (409), so booking history is never lost.
- **Search includes past events**, which lets administrators find and manage them. `GET /api/events` returns upcoming ones only.

## Screenshots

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
collecting ... collected 90 items

tests/test_add_seats.py::test_admin_can_add_seats PASSED                 [  1%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[0] PASSED [  2%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[-10] PASSED [  3%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[2.5] PASSED [  4%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[5] PASSED [  5%]
tests/test_add_seats.py::test_invalid_seat_counts_are_rejected[None] PASSED [  6%]
tests/test_add_seats.py::test_non_admin_cannot_add_seats PASSED          [  7%]
tests/test_add_seats.py::test_adding_seats_to_a_missing_event_returns_404 PASSED [  8%]
tests/test_add_seats.py::test_add_seats_requires_authentication PASSED   [ 10%]
tests/test_auth.py::test_register_creates_a_non_admin_user_without_exposing_the_password PASSED [ 11%]
tests/test_auth.py::test_register_ignores_an_attempt_to_self_assign_admin PASSED [ 12%]
tests/test_auth.py::test_register_rejects_a_duplicate_email_regardless_of_case PASSED [ 13%]
tests/test_auth.py::test_register_rejects_an_invalid_email PASSED        [ 14%]
tests/test_auth.py::test_register_rejects_a_short_password PASSED        [ 15%]
tests/test_auth.py::test_login_returns_a_bearer_token PASSED             [ 16%]
tests/test_auth.py::test_login_rejects_a_wrong_password PASSED           [ 17%]
tests/test_auth.py::test_login_rejects_an_unknown_email PASSED           [ 18%]
tests/test_auth.py::test_me_returns_the_logged_in_user PASSED            [ 20%]
tests/test_auth.py::test_me_requires_a_valid_token PASSED                [ 21%]
tests/test_booking.py::test_booking_stores_a_record_and_reduces_seats PASSED [ 22%]
tests/test_booking.py::test_all_remaining_seats_can_be_booked PASSED     [ 23%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[0] PASSED [ 24%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[-1] PASSED [ 25%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[1.5] PASSED [ 26%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[2.0] PASSED [ 27%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[2] PASSED [ 28%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[True] PASSED [ 30%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[None] PASSED [ 31%]
tests/test_booking.py::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[11] PASSED [ 32%]
tests/test_booking.py::test_past_events_cannot_be_booked PASSED          [ 33%]
tests/test_booking.py::test_booking_a_missing_event_returns_404 PASSED   [ 34%]
tests/test_booking.py::test_booking_requires_authentication PASSED       [ 35%]
tests/test_booking.py::test_total_price_is_fixed_at_booking_time PASSED  [ 36%]
tests/test_booking.py::test_users_only_see_their_own_bookings_with_event_details PASSED [ 37%]
tests/test_booking.py::test_an_event_with_bookings_cannot_be_deleted PASSED [ 38%]
tests/test_cancel.py::test_owner_can_cancel_and_the_seats_are_returned PASSED [ 40%]
tests/test_cancel.py::test_only_the_owner_can_cancel PASSED              [ 41%]
tests/test_cancel.py::test_a_booking_cannot_be_cancelled_twice PASSED    [ 42%]
tests/test_cancel.py::test_cannot_cancel_after_the_event_has_started PASSED [ 43%]
tests/test_cancel.py::test_cancelling_a_missing_booking_returns_404 PASSED [ 44%]
tests/test_cancel.py::test_cancel_requires_authentication PASSED         [ 45%]
tests/test_event_code.py::test_creating_an_event_with_an_existing_code_is_rejected PASSED [ 46%]
tests/test_event_code.py::test_event_codes_are_unique_regardless_of_case_and_spacing PASSED [ 47%]
tests/test_event_code.py::test_updating_to_another_events_code_is_rejected_and_changes_nothing PASSED [ 48%]
tests/test_event_code.py::test_an_event_can_keep_its_own_code_when_updated PASSED [ 50%]
tests/test_events.py::test_admin_can_create_an_event PASSED              [ 51%]
tests/test_events.py::test_listing_returns_only_upcoming_events_soonest_first PASSED [ 52%]
tests/test_events.py::test_admin_can_update_an_event PASSED              [ 53%]
tests/test_events.py::test_admin_can_delete_an_event PASSED              [ 54%]
tests/test_events.py::test_updating_or_deleting_a_missing_event_returns_404 PASSED [ 55%]
tests/test_events.py::test_non_admin_cannot_manage_events PASSED         [ 56%]
tests/test_events.py::test_event_endpoints_require_authentication PASSED [ 57%]
tests/test_events.py::test_event_fields_are_validated PASSED             [ 58%]
tests/test_health.py::test_health_check_responds_ok PASSED               [ 60%]
tests/test_input_limits.py::test_ids_beyond_the_database_range_are_rejected[put-/api/events/1000000000000000000000000000000-body0] PASSED [ 61%]
tests/test_input_limits.py::test_ids_beyond_the_database_range_are_rejected[delete-/api/events/1000000000000000000000000000000-None] PASSED [ 62%]
tests/test_input_limits.py::test_ids_beyond_the_database_range_are_rejected[post-/api/events/1000000000000000000000000000000/book-body2] PASSED [ 63%]
tests/test_input_limits.py::test_ids_beyond_the_database_range_are_rejected[post-/api/events/1000000000000000000000000000000/add-seats-body3] PASSED [ 64%]
tests/test_input_limits.py::test_ids_beyond_the_database_range_are_rejected[post-/api/bookings/1000000000000000000000000000000/cancel-None] PASSED [ 65%]
tests/test_input_limits.py::test_an_enormous_ticket_count_is_rejected PASSED [ 66%]
tests/test_input_limits.py::test_a_date_that_cannot_be_converted_to_utc_is_rejected PASSED [ 67%]
tests/test_input_limits.py::test_unreasonable_ticket_prices_are_rejected[1e+308] PASSED [ 68%]
tests/test_input_limits.py::test_unreasonable_ticket_prices_are_rejected[10.999] PASSED [ 70%]
tests/test_input_limits.py::test_inverted_search_ranges_are_explained[price_min=10&price_max=1] PASSED [ 71%]
tests/test_input_limits.py::test_inverted_search_ranges_are_explained[date_from=2031-02-01&date_to=2031-01-01] PASSED [ 72%]
tests/test_input_limits.py::test_a_password_bcrypt_would_silently_truncate_is_rejected PASSED [ 73%]
tests/test_search.py::test_search_filters[params0-expected0] PASSED      [ 74%]
tests/test_search.py::test_search_filters[params1-expected1] PASSED      [ 75%]
tests/test_search.py::test_search_filters[params2-expected2] PASSED      [ 76%]
tests/test_search.py::test_search_filters[params3-expected3] PASSED      [ 77%]
tests/test_search.py::test_search_filters[params4-expected4] PASSED      [ 78%]
tests/test_search.py::test_search_filters[params5-expected5] PASSED      [ 80%]
tests/test_search.py::test_search_filters[params6-expected6] PASSED      [ 81%]
tests/test_search.py::test_search_filters[params7-expected7] PASSED      [ 82%]
tests/test_search.py::test_search_filters[params8-expected8] PASSED      [ 83%]
tests/test_search.py::test_search_filters[params9-expected9] PASSED      [ 84%]
tests/test_search.py::test_search_filters[params10-expected10] PASSED    [ 85%]
tests/test_search.py::test_search_treats_wildcard_characters_literally PASSED [ 86%]
tests/test_search.py::test_search_includes_past_events PASSED            [ 87%]
tests/test_search.py::test_search_rejects_malformed_dates_and_categories PASSED [ 88%]
tests/test_search.py::test_search_requires_authentication PASSED         [ 90%]
tests/test_search.py::test_search_honours_the_offset_of_a_midnight_timestamp PASSED [ 91%]
tests/test_security_and_concurrency.py::test_expired_and_forged_tokens_are_refused PASSED [ 92%]
tests/test_security_and_concurrency.py::test_simultaneous_buyers_cannot_oversell PASSED [ 93%]
tests/test_security_and_concurrency.py::test_simultaneous_cancellations_return_the_seats_once PASSED [ 94%]
tests/test_seed_admin.py::test_seeding_creates_an_admin_who_can_log_in PASSED [ 95%]
tests/test_seed_admin.py::test_seeding_is_idempotent_and_promotes_an_existing_user PASSED [ 96%]
tests/test_seed_admin.py::test_promoting_an_account_replaces_its_password PASSED [ 97%]
tests/test_seed_admin.py::test_seeding_refuses_credentials_that_could_never_log_in[boss@example.com-abc] PASSED [ 98%]
tests/test_seed_admin.py::test_seeding_refuses_credentials_that_could_never_log_in[boss-boss-pass-123] PASSED [100%]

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
app/clock.py                         12      0   100%
app/core/__init__.py                  0      0   100%
app/core/config.py                    6      0   100%
app/core/security.py                 19      0   100%
app/database.py                      14      0   100%
app/dependencies.py                  18      0   100%
app/errors.py                        28      0   100%
app/main.py                          24      0   100%
app/models.py                        43      0   100%
app/routers/__init__.py               0      0   100%
app/routers/auth.py                  19      0   100%
app/routers/bookings.py              18      0   100%
app/routers/events.py                28      0   100%
app/routers/params.py                 3      0   100%
app/schemas.py                       95      1    99%   87
app/seed_admin.py                    27      7    74%   36-41, 45
app/services/__init__.py              0      0   100%
app/services/auth_service.py         22      0   100%
app/services/booking_service.py      44      0   100%
app/services/event_service.py        48      0   100%
---------------------------------------------------------------
TOTAL                               468      8    98%
======================== 90 passed, 1 warning in 6.14s =========================
```

## My AI Usage

> **DRAFT: review and rewrite in your own words before submitting.**

### Tools

Claude (Anthropic), model Claude Sonnet 5.5, in the Claude desktop app, with a sandboxed shell for running code. The chat history is in [`prompts/`](prompts/).

### How I used it

- I wrote the specification: stack, endpoints, business rules, TDD workflow and order of work.
- Claude found the assessment email and read the brief to compare it with my specification.
- Claude wrote the tests, the backend, the frontend, the CI workflow and this README, and made the commits. It ran pytest at each red and green step.
- I then asked it to look for more edge cases. It probed the API and found crashes on extreme input, an admin account takeover through pre-registration, and a dropped timezone offset. Each was fixed test-first.
- Claude checked the running app with a Playwright script covering the admin and user flows. That script is not part of the repository.
- Every commit carries a `Co-authored-by: Claude` trailer.

_[Add what you reviewed, ran, changed or rejected yourself.]_

### Reflection (draft)

AI made this much faster: most of the work became specifying behaviour precisely and checking the result, not typing code. Writing the business rules as a list up front paid off, because each one mapped directly to a group of tests.

The risk is accepting code I cannot explain. The parts I want to be able to defend are the atomic seat update, the strict integer validation, how JWT authentication flows through FastAPI dependencies, and why events with bookings cannot be deleted.

_[Your own view: what surprised you, what you would do differently, what you learned.]_
