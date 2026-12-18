================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1 (flask-cors 5.0.1), SQLite (sqlite3, file `loja.db`)
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 7 | HIGH: 8 | MEDIUM: 6 | LOW: 5

## Findings

### [CRITICAL] SQL injection in every query (SEC-01)
File: models.py:28, 48-49, 58-60, 68, 92, 110, 127-128, 140, 149-150, 155, 158-160, 164-165, 174, 188, 192, 220, 224, 280, 291-297
Description: Every query is built by concatenating request values (name, e-mail, password, search term, category, status, ids) into the SQL text. No placeholders are used.
Impact: Anyone can read, alter or destroy the whole database; the login can be bypassed.
Evidence: Scenario run. `POST /login` with `' OR 1=1 --` returned 200 (expected 401). `GET /produtos/busca?q=o'` returned 500 with an SQL error.
Recommendation: Use `?` placeholders for every value (R01).

### [CRITICAL] Route that executes client-supplied SQL and a public database wipe (SEC-02)
File: app.py:47-57, 59-78
Description: `/admin/query` runs any SQL string sent in the body. `/admin/reset-db` deletes all rows of four tables. Neither requires authentication.
Impact: Total data theft or loss by any anonymous caller.
Evidence: Scenario run. Anonymous `POST /admin/query` returned 200. Anonymous `POST /admin/reset-db` returned 200 and `produtos` went from 10 rows to 0.
Recommendation: Remove `/admin/query`. Keep `/admin/reset-db` only behind admin authentication (and not outside debug/test configuration) (R04).

### [CRITICAL] Secret key hardcoded and returned by /health (SEC-03)
File: app.py:7, controllers.py:285-289
Description: `SECRET_KEY` is a literal in the source, and `/health` returns it together with `debug` and `db_path`.
Impact: Anyone can read the key (the secret value is not reproduced here), which would allow forging anything signed with it.
Evidence: Scenario run. `GET /health` contains the `secret_key`, `debug` and `db_path` fields.
Recommendation: Read the secret from the environment (`SECRET_KEY`), remove these fields from `/health` (R02).

### [CRITICAL] Passwords stored in plain text (SEC-04)
File: models.py:122-131, database.py:75-83
Description: `criar_usuario` stores the password as received; login compares it in SQL. The seeded users also have plain-text passwords.
Impact: A database leak exposes every password.
Evidence: Scenario run. After boot, 3 of 3 seeded users have a plain-text password in `usuarios.senha`.
Recommendation: Hash with `werkzeug.security`; seed hashed passwords; convert any plain-text row on first login (R03).

### [CRITICAL] Password returned in API responses (SEC-05)
File: models.py:72-103, controllers.py:128-144
Description: `get_todos_usuarios` and `get_usuario_por_id` put `senha` in the dict that is returned by `GET /usuarios` and `GET /usuarios/<id>`.
Impact: Every user's password is readable by any caller.
Evidence: Scenario run. Both responses contain the `senha` field.
Recommendation: Remove the field from the serialization (R03).

### [CRITICAL] No authentication anywhere: destructive and private routes are open (SEC-06, SEC-07)
File: app.py:11-28; controllers.py:24-109, 128-144, 188-262
Description: There is no token, session or middleware. Anonymous callers can create, edit and delete products, list all users, list all orders, read the sales report, and place orders or read orders for any `usuario_id` sent in the URL or body. `/login` returns user data but nothing is ever issued or checked.
Impact: Anyone can delete the catalog, read other customers' data and the company's revenue, and act as any user.
Evidence: Scenario run. Anonymous `DELETE /produtos/1` 200, `POST /produtos` 201, `GET /usuarios` 200, `GET /pedidos` 200, `GET /pedidos/usuario/2` 200, `GET /relatorios/vendas` 200, `POST /pedidos` 201.
Recommendation: Login issues a signed token; middleware requires it on everything except catalog reads, health, login and sign-up; admin-only for product writes, reports, user list and order status; a customer sees only their own orders and `usuario_id` comes from the token (R04).

### [CRITICAL] God files: routes, SQL, logic and four domains mixed (ARC-01)
File: models.py:1-314, controllers.py:1-292, app.py:1-88
Description: `models.py` holds the SQL, serialization and business rules (order totals, stock, discount) of products, users, orders and reports. `app.py` mixes the composition root with two admin handlers that talk to the database directly. `controllers.py` also queries the database (`health_check`).
Impact: No layer can be changed or tested alone; this is the root of most other findings.
Evidence: Confirmed by reading.
Recommendation: MVC split by domain: `models/`, `controllers/`, `views/` (blueprints), `services/`, `middlewares/`, `config/` (R05).

### [HIGH] Debug on and server exposed on all interfaces (SEC-10)
File: app.py:8, 88
Description: `DEBUG=True` and `debug=True` are hardcoded, and the server binds to `0.0.0.0:5000` with the Werkzeug debugger.
Impact: The interactive debugger allows remote code execution to anyone who can reach the port.
Evidence: Confirmed by reading.
Recommendation: `DEBUG` false by default and `HOST`/`PORT` from the environment, default `127.0.0.1` (R02).

### [HIGH] Business logic in the wrong layer (ARC-02)
File: models.py:133-169, 256-262; controllers.py:208-210, 242-250
Description: Order total calculation, stock checks and the revenue discount tiers (10%, 5%, 2%) live in the data-access module. Order and status side effects live in the handlers.
Impact: Rules cannot be reused or tested without a database and HTTP.
Evidence: Confirmed by reading.
Recommendation: Move rules to a `services/` layer; models only do persistence (R05).

### [HIGH] Global mutable database connection shared by all requests (ARC-03)
File: database.py:4-10
Description: A module-level `db_connection` is created once and shared by every request (`check_same_thread=False`).
Impact: A request that fails after a write leaves a pending transaction that another request's `commit` then persists (see DAT-01).
Evidence: Confirmed by reading; consequence proven in DAT-01.
Recommendation: One connection per request in `flask.g`, closed on teardown (R06).

### [HIGH] Multi-write order creation without a transaction (DAT-01)
File: models.py:133-169
Description: `criar_pedido` inserts the order, the items and updates the stock with no rollback on error, over the shared connection.
Impact: A failure midway leaves a half-written order that a later commit persists.
Evidence: Scenario run. A failing stock update returned an error; after the next successful write, `SELECT COUNT(*) FROM pedidos` returned 1 (expected 0).
Recommendation: One transaction with rollback on error (R07).

### [HIGH] Order invariants not enforced (DAT-02)
File: models.py:139-146; controllers.py:195-203
Description: Stock is checked item by item, so the same product repeated in the list can exceed the stock. Quantities are not validated, so zero or negative values are accepted.
Impact: Negative stock and orders with negative totals.
Evidence: Scenario run. Two items of 20 for a product with stock 30 returned 201 and stock became -10. Quantity -5 returned 201 and created an order.
Recommendation: Aggregate quantities per product, require integers >= 1, check totals against stock (R09).

### [HIGH] Broken referential integrity and missing uniqueness (DAT-03)
File: models.py:122-131, 133-169, 275-283, 65-70
Description: An order can be created for a nonexistent user; changing the status of a nonexistent order answers success; two users can share the same e-mail (no `UNIQUE`); deleting a product leaves `itens_pedido` rows pointing to it (shown as "Desconhecido" at models.py:196).
Impact: Orphan records and ambiguous logins.
Evidence: Scenario run. Order for user 9999 returned 201; `PUT /pedidos/9999/status` returned 200; a duplicate e-mail returned 201.
Recommendation: Check references, return 404/409, add `UNIQUE` on e-mail (R09).

### [HIGH] Order status without a state machine; cancelling does not restore stock (DAT-05)
File: models.py:275-283; controllers.py:237-255
Description: Any status can be set from any status. On cancel the code only prints "Devolver estoque" and does nothing.
Impact: Stock is lost forever on cancellation; cancelled orders can be re-approved.
Evidence: Scenario run. After cancelling an order of 4 units, stock stayed 26 (expected 30). A cancelled order was set to `aprovado` with 200.
Recommendation: Define allowed transitions; restore stock on cancel, in the same transaction (R13).

### [HIGH] Sales report counts cancelled orders as revenue (DAT-07)
File: models.py:242-248, 256-272
Description: Revenue, discount and average ticket sum all orders regardless of status. Severity raised from the catalog default because it produces wrong financial data.
Impact: Revenue is overstated.
Evidence: Scenario run. With the only order cancelled, `faturamento_bruto` was 1199.6 (expected 0).
Recommendation: Exclude cancelled orders from revenue and average ticket; keep status counts (R13).

### [MEDIUM] Unrestricted CORS (SEC-11)
File: app.py:9
Description: `CORS(app)` allows every origin.
Impact: Any website can call the API from a user's browser.
Evidence: Confirmed by reading.
Recommendation: Origins from configuration (`CORS_ORIGINS`) (R02).

### [MEDIUM] External effects coupled to handlers (ARC-04)
File: controllers.py:208-210, 247-250
Description: E-mail, SMS and push are simulated with `print` inside the route.
Impact: No place to plug a real integration; handlers do too much.
Evidence: Confirmed by reading.
Recommendation: A notification service called from the order service (R05).

### [MEDIUM] No central error handling (ARC-05)
File: controllers.py:6-12 and 16 other handlers; app.py:77-78
Description: The same `try/except Exception` returning 500 is repeated in every handler.
Impact: Inconsistent errors, duplicated code.
Evidence: Confirmed by reading (scan: 17 generic `except`).
Recommendation: Register error handlers once and let handlers raise domain errors (R08).

### [MEDIUM] N+1 queries when listing orders (DAT-04)
File: models.py:187-193, 219-225
Description: For each order one query loads its items and for each item one more loads the product name.
Impact: Query count grows with the data.
Evidence: Confirmed by reading.
Recommendation: One JOIN query grouped in memory (R11).

### [MEDIUM] Input without type or range validation (DAT-06)
File: controllers.py:43-50, 87-90, 118-121, 169-171, 239-240
Description: Numeric comparisons run directly on whatever JSON type arrives; create and update validate differently (update skips the name length and category checks); `login` and `status` crash on a missing or non-object body; `preco_min`/`preco_max` raise on non-numeric text.
Impact: 500 responses for bad input.
Evidence: Scenario run. `POST /produtos` with `preco: "abc"` returned 500.
Recommendation: A shared validator used by create and update, `get_json(silent=True)` with a 400 (R09).

### [MEDIUM] Duplicated logic (QLT-03)
File: models.py:10-21, 31-40, 304-313; models.py:171-233; models.py:79-86, 95-102
Description: The product dict is built three times, the user dict twice, and `get_pedidos_usuario`/`get_todos_pedidos` are near copies.
Impact: A field change must be made in several places.
Evidence: Confirmed by reading.
Recommendation: One serializer per entity and one order loader (R05).

### [LOW] Error details leaked and swallowed (QLT-02)
File: controllers.py:12, 22, 62, 96 and 15 more; app.py:78; controllers.py:292
Description: `str(e)` is returned to the client in 20 places.
Impact: Internal details (SQL text, paths) reach the caller.
Evidence: Scenario run for the SQL error (see SEC-01).
Recommendation: Log the error, return a generic message (R08).

### [LOW] Dead code and unused imports (QLT-04)
File: database.py:2, models.py:2
Description: `os` and `sqlite3` are imported and never used.
Impact: Noise.
Evidence: Confirmed by reading.
Recommendation: Remove (R15).

### [LOW] Bad names and magic numbers (QLT-05)
File: controllers.py:14, 56, 64, 136; models.py:256-262; controllers.py:52, 242
Description: `id` shadows a builtin; discount thresholds and rates, valid categories and statuses are literals in the code.
Impact: Hard to read and change.
Evidence: Confirmed by reading. Contract field names stay as they are.
Recommendation: Named constants in a config/constants module (R15).

### [LOW] print used as logging (QLT-06)
File: controllers.py:8, 57, 106, 161, 179, 182, 208-210, 219, 248, 250; app.py:56, 83-86
Description: 19 `print` calls act as logs.
Impact: No levels or structure.
Evidence: Confirmed by reading.
Recommendation: The `logging` module (R10).

### [LOW] User e-mail written to logs (SEC-09)
File: controllers.py:161, 179, 182
Description: E-mail addresses are printed on sign-up and on login success and failure. No password or token is logged.
Impact: Personal data in logs. Severity LOW because only the e-mail is logged.
Evidence: Confirmed by reading.
Recommendation: Log the user id only (R10).

## Deprecated APIs
No deprecated API usage found.

## Phase 3 plan
- Target structure: root `app.py` (thin entry) + `src/app.py` (`create_app`), `src/config/settings.py`, `src/database.py`, `src/models/{produto,usuario,pedido}_model.py`, `src/services/{auth,pedido,relatorio,notificacao}_service.py`, `src/controllers/*_controller.py`, `src/views/*_routes.py` (blueprints), `src/middlewares/{auth,error_handler}.py`, `.env.example`, updated README.
- Behavior changes (declared):
  - Token authentication added; `/login` now returns a `token` (SEC-06). Product writes, user list, orders, reports and order status require it (admin where applicable); a customer can only create and read their own orders. Anonymous calls get 401/403.
  - `/admin/query` removed; `/admin/reset-db` requires admin (SEC-02).
  - `senha` removed from user responses; `secret_key`, `debug` and `db_path` removed from `/health` (SEC-03, SEC-05).
  - Stricter validation: 400 for invalid quantities/types, 404 for unknown users/orders, 409 for duplicate e-mail and forbidden status transitions (DAT-02, DAT-03, DAT-05, DAT-06).
  - Cancelling an order restores stock; the sales report excludes cancelled orders (DAT-05, DAT-07).
  - Generic 500 messages instead of `str(e)` (QLT-02).
  - Existing plain-text passwords are converted on first login (SEC-04).
- Out of scope: real e-mail/SMS/push delivery (only a service boundary is created); token refresh/revocation; schema migrations beyond the e-mail `UNIQUE` index.

================================
Total: 26 findings
================================
