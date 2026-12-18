================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 (Flask-SQLAlchemy 3.1.1, SQLite)
Files:   15 analyzed | ~1158 lines of code

## Summary
CRITICAL: 5 | HIGH: 4 | MEDIUM: 7 | LOW: 4

## Findings

### [CRITICAL] Secrets hardcoded in the source (SEC-03)
File: app.py:13, services/notification_service.py:9-10
Description: `SECRET_KEY` is a literal in `app.py`, and the SMTP user and password are literals in `NotificationService.__init__`.
Impact: Anyone with read access to the repository has the signing key and the mail credentials; they cannot be rotated without a code change.
Evidence: Confirmed by reading (values not reproduced here).
Recommendation: Read both from environment variables through a `config/settings.py`, and document them in `.env.example` (R02)

### [CRITICAL] Passwords hashed with unsalted MD5 (SEC-04)
File: models/user.py:29, models/user.py:32
Description: `set_password` and `check_password` use `hashlib.md5` with no salt.
Impact: A leaked database is cracked in seconds; equal passwords produce equal hashes.
Evidence: Scenario "SEC-04 password is not stored as 32-char MD5" reproduces it: after the seed, `length(password) = 32` is true for user 1.
Recommendation: Use `werkzeug.security` hashing and upgrade legacy MD5 hashes on first successful login so existing accounts keep working (R03)

### [CRITICAL] Password hash returned in API responses (SEC-05)
File: models/user.py:21 (used at routes/user_routes.py:33, 85, 129, 209)
Description: `User.to_dict()` includes the `password` field, and four endpoints return it.
Impact: `GET /users/<id>`, `POST /users`, `PUT /users/<id>` and `POST /login` hand the stored hash to the client.
Evidence: Scenarios "SEC-05 user detail does not expose password" and "SEC-05 login response does not expose password" reproduce it (`password` and `user.password` are present in the response).
Recommendation: Remove `password` from the serialization (R03)

### [CRITICAL] No authentication on any route, including destructive ones (SEC-06)
File: routes/user_routes.py:134-151, routes/task_routes.py:225-238, routes/report_routes.py:211-223, routes/report_routes.py:12-101, routes/user_routes.py:10-40
Description: No route checks who is calling. Anonymous callers can delete users (and their tasks), delete tasks and categories, edit any user, read every user's e-mail and read the management reports.
Impact: Total loss of access control: any client can wipe or alter all data.
Evidence: Scenarios "SEC-06 anonymous cannot delete a user" (DELETE /users/2 answered 200 and the row was gone), "SEC-06 anonymous cannot read the summary report" (200) and "SEC-06 anonymous cannot delete a task" (200) reproduce it.
Recommendation: Add a token-checking middleware; only `/`, `/health`, `/login` and `POST /users` stay public; user deletion and role changes require the admin role (R04)

### [CRITICAL] Privilege escalation: `role` taken from the request body (SEC-08)
File: routes/user_routes.py:52, routes/user_routes.py:71-78, routes/user_routes.py:119-122
Description: Anyone can create a user with `"role": "admin"`, and `PUT /users/<id>` lets any caller change any role.
Impact: Self-service admin.
Evidence: Scenario "SEC-08 sign-up cannot choose the admin role" reproduces it: `POST /users` with `role: admin` answered 201 and stored `admin`.
Recommendation: Ignore `role` on sign-up (always `user`); only an admin may set it on update (R04)

### [HIGH] Fake authentication token (SEC-07)
File: routes/user_routes.py:207-211
Description: `/login` returns `'fake-jwt-token-' + user.id`. The token is never validated anywhere, and `User.is_admin` (models/user.py:34) has no caller.
Impact: The token proves nothing and is trivially forgeable (`fake-jwt-token-1`).
Evidence: Scenario "SEC-07 forged token is rejected": `DELETE /users/2` with the forged token `fake-jwt-token-1` answered 200 instead of 401.
Recommendation: Issue a signed, expiring token (`itsdangerous`) and validate it in the auth middleware (R04)

### [HIGH] Debug mode and all-interface binding hardcoded (SEC-10)
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)`.
Impact: The Werkzeug debugger (remote code execution) is exposed on every network interface.
Evidence: Confirmed by reading.
Recommendation: Read host, port and debug from the environment, defaulting to `127.0.0.1` with debug off (R02)

### [HIGH] Overdue rule is wrong and copied seven times (DAT-02)
File: routes/task_routes.py:30-39, routes/task_routes.py:71-80, routes/task_routes.py:284-287, routes/report_routes.py:34-43, routes/report_routes.py:132-135, routes/user_routes.py:171-180, models/task.py:50-60
Description: `due_date` is a date at 00:00 (`%Y-%m-%d`) compared with `utcnow()`. A task due today counts as overdue from one second after midnight.
Impact: Tasks are shown as overdue (and counted in `/tasks/stats`, `/reports/summary`, `/reports/user/<id>`) on the very day they are due.
Evidence: Scenario "DAT-02 task due today is not overdue yet" reproduces it: a task created with today's date came back with `overdue: true`.
Recommendation: One `Task.is_overdue()` that treats a task as overdue only after its due day has ended, used by every endpoint (R09, R05)

### [HIGH] Business logic and data access inside the HTTP handlers; no controller layer (ARC-02)
File: routes/task_routes.py:11-299, routes/user_routes.py:10-211, routes/report_routes.py:12-223
Description: Every handler validates, queries, computes (statistics, overdue, completion rate) and serializes. There is no controller or service layer, and `report_routes.py` also holds the whole categories CRUD (lines 157-223) under a "reports" blueprint.
Impact: Nothing is reusable or testable without HTTP; domains are mixed.
Evidence: Confirmed by reading.
Recommendation: Thin route modules, controllers per resource, a service layer for rules and reports, categories in their own blueprint (R05)

### [MEDIUM] Unrestricted CORS (SEC-11)
File: app.py:15
Description: `CORS(app)` allows every origin.
Impact: Any website can call the API from a user's browser.
Evidence: Confirmed by reading.
Recommendation: Origins from configuration (`CORS_ORIGINS`) (R02)

### [MEDIUM] Input without type or range validation (DAT-06)
File: routes/task_routes.py:113, routes/task_routes.py:167, routes/task_routes.py:182, routes/task_routes.py:261, routes/task_routes.py:264, routes/report_routes.py:196-197
Description: `priority < 1` and `len(title)` are applied to whatever type arrived; `int(priority)` and `int(user_id)` run on raw query strings; `PUT /categories/<id>` reads `data` without checking it. Create and update validate differently.
Impact: A bad type becomes a 500 (or a 415 for a missing body) instead of a 400.
Evidence: Scenarios "DAT-06 non-numeric priority" (POST /tasks answered 500), "DAT-06 non-numeric search filter" (GET /tasks/search?priority=abc answered 500) and "DAT-06 category update without a body" (415) reproduce it.
Recommendation: One shared validation layer used by create and update, answering 400 (R09)

### [MEDIUM] N+1 queries (DAT-04)
File: routes/task_routes.py:42, routes/task_routes.py:51, routes/user_routes.py:22, routes/report_routes.py:56, routes/report_routes.py:163
Description: Per-row `Query.get` calls in `GET /tasks`, a lazy `len(u.tasks)` per user in `GET /users`, a per-user task query in the summary report and a per-category count in `GET /categories`.
Impact: Query count grows with the number of rows.
Evidence: Confirmed by reading.
Recommendation: Eager loading and grouped counts (R11)

### [MEDIUM] No central error handling (ARC-05)
File: routes/task_routes.py:62, routes/task_routes.py:151-154, routes/task_routes.py:221-223, routes/task_routes.py:236, routes/user_routes.py:87-90, routes/user_routes.py:130, routes/user_routes.py:149, routes/report_routes.py:186, routes/report_routes.py:207, routes/report_routes.py:221
Description: The same try/except-rollback-500 block is repeated in every handler and no error handler is registered, so unexpected errors reach the client as Flask's default pages.
Impact: Inconsistent error format; failures hidden in `except:` blocks.
Evidence: Confirmed by reading.
Recommendation: A central JSON error handler and a domain error type (R08)

### [MEDIUM] Duplicated serialization and validation (QLT-03)
File: routes/task_routes.py:17-59, models/task.py:23-36, routes/user_routes.py:162-181, utils/helpers.py:19-23, utils/helpers.py:57-108
Description: Task serialization exists three times; `validate_email` and `process_task_data` in `helpers.py` duplicate the validations the routes repeat inline, and nobody calls them. `Task.validate_status` and `validate_priority` also have no caller.
Impact: Fixes land in one copy and not the others.
Evidence: Confirmed by reading.
Recommendation: One serializer and one validator per resource (R05)

### [MEDIUM] Notification service defined but never used (ARC-04)
File: services/notification_service.py:4-48
Description: No module imports `NotificationService`. It would also open an SMTP connection synchronously inside whatever handler called it.
Impact: Dead code that carries a credential (see SEC-03).
Evidence: Confirmed by reading (no importer in the project).
Recommendation: Keep it as an injected service, with its configuration from the environment and nothing coupled to handlers (R05)

### [MEDIUM] Deprecated APIs (QLT-07)
File: see "Deprecated APIs" below
Description: 16 `Model.query.get(...)` calls (legacy in SQLAlchemy 2.0) and 22 `datetime.utcnow` uses (deprecated since Python 3.12).
Impact: Warnings now, removal later.
Evidence: Confirmed by `scan.py` and by reading.
Recommendation: `db.session.get(Model, id)` and `datetime.now(timezone.utc)` (R14)

### [LOW] Bare `except:` and swallowed errors (QLT-02)
File: routes/report_routes.py:186, 207, 221; routes/task_routes.py:62, 137, 204, 236; routes/user_routes.py:130, 149; utils/helpers.py:46, 49, 88
Description: 12 bare `except:` clauses; `GET /tasks` answers a generic 500 for every failure.
Impact: Real errors are hidden.
Evidence: Confirmed by reading.
Recommendation: Specific exceptions, with logging (R08)

### [LOW] Unused imports, dead code and unused dependencies (QLT-04)
File: app.py:7, models/task.py:3, routes/task_routes.py:7, routes/user_routes.py:6, routes/report_routes.py:7-8, utils/helpers.py:3-7, requirements.txt
Description: 16 unused imports; `helpers.py` functions with no caller (`format_date`, `calculate_percentage` are imported by the reports but never used; `generate_id`, `log_action`, `sanitize_string`, `is_valid_color` and others); `marshmallow` and `requests` are declared and never imported.
Impact: Noise.
Evidence: Confirmed by `scan.py` and by reading.
Recommendation: Remove (R15)

### [LOW] Magic values and one-letter names (QLT-05)
File: routes/report_routes.py:24-28, routes/task_routes.py:110, routes/user_routes.py:64, routes/user_routes.py:71, utils/helpers.py:110-116
Description: Status, role and length limits are written as literals in each handler. The constants that exist in `helpers.py:110-116` are used nowhere. Variables such as `p1`..`p5`, `t`, `u`, `c`.
Impact: Rules drift between handlers.
Evidence: Confirmed by reading.
Recommendation: One constants module (R15)

### [LOW] `print` used as logging (QLT-06)
File: routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24; utils/helpers.py:39, 41; seed.py:93-96
Description: 15 `print` calls in application code.
Impact: No levels, no format.
Evidence: Confirmed by `scan.py`.
Recommendation: The `logging` module (R10)

## Deprecated APIs
- `Model.query.get(...)` at routes/report_routes.py:105, 192, 213; routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227; routes/user_routes.py:29, 94, 136, 155 → `db.session.get(Model, id)`
- `datetime.utcnow()` at models/category.py:11, models/task.py:15-16, 52, models/user.py:14, routes/report_routes.py:35, 42, 45, 71, 133, routes/task_routes.py:31, 72, 215, 285, routes/user_routes.py:172, services/notification_service.py:35, utils/helpers.py:38, seed.py:66-74 → `datetime.now(timezone.utc)`

## Phase 3 plan
- Target structure: models/ and routes/ stay where they are, and the project gains the missing layers.
  ```
  app.py                    # create_app() + thin entry point; `python app.py` keeps working
  config/settings.py        # environment-driven settings
  database.py
  models/                   # user, task, category (no password in to_dict)
  controllers/              # auth, user, task, category, report
  routes/                   # thin blueprints: task, user, category, report, auth
  services/                 # task rules (overdue), report aggregation, notification service
  middlewares/              # auth.py (token + admin check), error_handler.py
  utils/                    # shared validators and constants
  seed.py                   # uses create_app()
  .env.example, README.md
  ```
- Behavior changes:
  - Every route except `/`, `/health`, `/login` and `POST /users` requires `Authorization: Bearer <token>` (SEC-06).
  - `/login` returns a signed, expiring token (SEC-07).
  - `DELETE /users/<id>` and changing a role require an admin token (SEC-06, SEC-08).
  - `POST /users` ignores `role` and always creates `user` (SEC-08).
  - `password` disappears from every user response (SEC-05).
  - Passwords are stored with a salted hash; old MD5 hashes are upgraded on first login (SEC-04).
  - A task is overdue only after its due day has ended (DAT-02).
  - Wrong types in priority, filters and bodies answer 400 instead of 500/415 (DAT-06).
  - The server binds to `127.0.0.1` with debug off by default (SEC-10).
- Out of scope: wiring `NotificationService` into any endpoint (no requirement, only its config moves to the environment); adding pagination; replacing validation with marshmallow. Checked and not a finding: deleting a category does not leave orphan tasks, because SQLAlchemy sets `category_id` to NULL (scenario did not reproduce it).

================================
Total: 20 findings
================================
