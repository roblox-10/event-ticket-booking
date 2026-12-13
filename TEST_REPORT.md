# Test report

Generated 2026-12-13 on Linux with Python 3.13.18 and Node v22.23.5.

## Backend (pytest with coverage)
```
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.2.0, pluggy-1.7.0 -- repo/backend/../../venv/bin/python
rootdir: repo/backend
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 50 items

tests/test_admin.py::test_create_admin_makes_an_admin_account PASSED     [  2%]
tests/test_admin.py::test_create_admin_promotes_an_existing_user PASSED  [  4%]
tests/test_auth.py::test_register_creates_user_without_exposing_password PASSED [  6%]
tests/test_auth.py::test_register_rejects_duplicate_email_ignoring_case PASSED [  8%]
tests/test_auth.py::test_login_returns_token_that_identifies_the_user PASSED [ 10%]
tests/test_auth.py::test_login_rejects_wrong_password PASSED             [ 12%]
tests/test_auth.py::test_protected_route_rejects_missing_or_invalid_token PASSED [ 14%]
tests/test_auth.py::test_register_rejects_password_longer_than_72_bytes PASSED [ 16%]
tests/test_bookings.py::test_booking_is_recorded_and_reduces_seats PASSED [ 18%]
tests/test_bookings.py::test_ticket_count_must_be_a_positive_whole_number[0] PASSED [ 20%]
tests/test_bookings.py::test_ticket_count_must_be_a_positive_whole_number[-1] PASSED [ 22%]
tests/test_bookings.py::test_ticket_count_must_be_a_positive_whole_number[1.5] PASSED [ 24%]
tests/test_bookings.py::test_ticket_count_must_be_a_positive_whole_number[2] PASSED [ 26%]
tests/test_bookings.py::test_ticket_count_must_be_a_positive_whole_number[True] PASSED [ 28%]
tests/test_bookings.py::test_cannot_book_more_than_the_seats_available PASSED [ 30%]
tests/test_bookings.py::test_cannot_book_a_past_event PASSED             [ 32%]
tests/test_bookings.py::test_cannot_book_an_unknown_event PASSED         [ 34%]
tests/test_bookings.py::test_users_see_only_their_own_bookings PASSED    [ 36%]
tests/test_bookings.py::test_cancelling_returns_the_seats PASSED         [ 38%]
tests/test_bookings.py::test_a_booking_cannot_be_cancelled_twice PASSED  [ 40%]
tests/test_bookings.py::test_only_the_owner_can_cancel PASSED            [ 42%]
tests/test_bookings.py::test_cannot_cancel_after_the_event_starts PASSED [ 44%]
tests/test_bookings.py::test_cancelling_an_unknown_booking_is_not_found PASSED [ 46%]
tests/test_events.py::test_admin_can_add_an_event PASSED                 [ 48%]
tests/test_events.py::test_only_admins_can_add_events PASSED             [ 50%]
tests/test_events.py::test_duplicate_event_code_is_rejected PASSED       [ 52%]
tests/test_events.py::test_invalid_event_details_are_rejected[name-  ] PASSED [ 54%]
tests/test_events.py::test_invalid_event_details_are_rejected[price--1] PASSED [ 56%]
tests/test_events.py::test_invalid_event_details_are_rejected[seats_available--5] PASSED [ 58%]
tests/test_events.py::test_invalid_event_details_are_rejected[seats_available-1.5] PASSED [ 60%]
tests/test_events.py::test_list_shows_only_upcoming_events_soonest_first PASSED [ 62%]
tests/test_events.py::test_listing_requires_login PASSED                 [ 64%]
tests/test_events.py::test_search_filters_events[params0-expected0] PASSED [ 66%]
tests/test_events.py::test_search_filters_events[params1-expected1] PASSED [ 68%]
tests/test_events.py::test_search_filters_events[params2-expected2] PASSED [ 70%]
tests/test_events.py::test_search_filters_events[params3-expected3] PASSED [ 72%]
tests/test_events.py::test_search_filters_events[params4-expected4] PASSED [ 74%]
tests/test_events.py::test_search_filters_events[params5-expected5] PASSED [ 76%]
tests/test_events.py::test_search_by_date_range PASSED                   [ 78%]
tests/test_events.py::test_admin_can_update_an_event PASSED              [ 80%]
tests/test_events.py::test_update_cannot_take_another_events_code PASSED [ 82%]
tests/test_events.py::test_admin_can_delete_an_event PASSED              [ 84%]
tests/test_events.py::test_update_and_delete_are_admin_only PASSED       [ 86%]
tests/test_events.py::test_update_or_delete_unknown_event_is_not_found PASSED [ 88%]
tests/test_events.py::test_admin_can_add_seats PASSED                    [ 90%]
tests/test_events.py::test_added_seats_must_be_a_positive_whole_number[0] PASSED [ 92%]
tests/test_events.py::test_added_seats_must_be_a_positive_whole_number[-5] PASSED [ 94%]
tests/test_events.py::test_added_seats_must_be_a_positive_whole_number[2.5] PASSED [ 96%]
tests/test_events.py::test_only_admins_can_add_seats PASSED              [ 98%]
tests/test_events.py::test_event_with_bookings_cannot_be_deleted PASSED  [100%]

=============================== warnings summary ===============================
../../venv/lib/python3.13/site-packages/fastapi/testclient.py:1
  venv/lib/python3.13/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================================ tests coverage ================================
_______________ coverage: platform linux, python 3.13.18-final-0 _______________

Name                      Stmts   Miss  Cover
---------------------------------------------
app/__init__.py               0      0   100%
app/create_admin.py          22      5    77%
app/database.py              11      4    64%
app/dependencies.py          18      0   100%
app/main.py                  14      0   100%
app/models.py                33      0   100%
app/money.py                 10      0   100%
app/routers/__init__.py       0      0   100%
app/routers/auth.py          28      0   100%
app/routers/bookings.py      21      0   100%
app/routers/events.py        73      0   100%
app/schemas.py               83      0   100%
app/security.py              21      0   100%
app/services.py              33      8    76%
app/time.py                   7      1    86%
---------------------------------------------
TOTAL                       374     18    95%
======================== 50 passed, 1 warning in 35.72s ========================
```

## Frontend (Vitest)
```

 RUN  v2.1.9 /tmp/kata/work/repo/frontend

 ✓ src/rules.test.js > canBook > allows an upcoming event with seats
 ✓ src/rules.test.js > canBook > blocks a sold out event
 ✓ src/rules.test.js > canBook > blocks an event that has started
 ✓ src/rules.test.js > canCancel > allows a confirmed booking before the event
 ✓ src/rules.test.js > canCancel > blocks cancelled bookings and started events
 ✓ src/rules.test.js > toQuery > drops empty filters and keeps zero
 ✓ src/rules.test.js > toQuery > turns picked days into a full local-day range

 Test Files  1 passed (1)
      Tests  7 passed (7)
   Start at  14:01:06
   Duration  272ms (transform 20ms, setup 0ms, collect 16ms, tests 3ms, environment 0ms, prepare 95ms)

```
