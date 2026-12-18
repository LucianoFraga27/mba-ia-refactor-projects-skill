================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   Node.js + Express 4.18 (sqlite3 5.1, in-memory database)
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 6 | HIGH: 6 | MEDIUM: 5 | LOW: 3

## Findings

### [CRITICAL] Secrets hardcoded in the source (SEC-03)
File: src/utils.js:3-4
Description: `config` holds `dbPass` and `paymentGatewayKey` (a `pk_live_` production key) as literals in the repository. `dbUser` and `smtpUser` sit next to them.
Impact: Anyone with read access to the repo gets the production gateway key and the DB password. Rotating them means changing the code.
Evidence: confirmed by reading (values not reproduced here).
Recommendation: Read them from environment variables through `config/index.js`, ship `.env.example` with placeholders, and rotate the exposed key. (R02)

### [CRITICAL] Home-made weak password hash and default password (SEC-04)
File: src/utils.js:17-23, src/AppManager.js:68, src/AppManager.js:18
Description: `badCrypto` concatenates the first 2 base64 characters of the password 10000 times and keeps 10 characters, so the "hash" depends only on the first 1-2 characters of the password. Users created at checkout without `pwd` get the default password `123456`. The seed user is stored in plain text.
Impact: Any passwords sharing the first characters collide, and the hash is trivially reversible. Accounts created without a password share a known one.
Evidence: confirmed by reading.
Recommendation: `crypto.scrypt` with a per-user salt and `timingSafeEqual`. Require a password at sign-up and drop the default. Hash the seed password. (R03)

### [CRITICAL] Card number and gateway key written to the log (SEC-09)
File: src/AppManager.js:45
Description: Each checkout logs the full card number and `paymentGatewayKey` with `console.log`.
Impact: PCI violation. Anyone with access to stdout or the log aggregator gets cards and the live key.
Evidence: confirmed by reading.
Recommendation: Log only the enrollment/user id (never card or key), through a logger. (R10)

### [CRITICAL] Administrative routes without authentication (SEC-06)
File: src/AppManager.js:80-129, src/AppManager.js:131-137
Description: `GET /api/admin/financial-report` and `DELETE /api/users/:id` check no credential at all.
Impact: Anonymous callers read per-course revenue and student names, and can delete any user.
Evidence: scenarios "SEC-06 report requires auth" (got 200, expected 401) and "SEC-06 delete requires auth" (got 200, expected 401): reproduced.
Recommendation: Add a login endpoint with a signed token and an `auth`/`requireAdmin` middleware on both routes. (R04)

### [CRITICAL] A non-string card crashes the whole process (QLT-01)
File: src/AppManager.js:46 (also :92, :104, :106)
Description: `cc.startsWith("4")` runs inside a DB callback with no type check. A numeric `card` throws `TypeError` outside any Express handler. `err` is ignored in the report queries and `enrollments.length` is read even when the query failed.
Impact: One unauthenticated request kills the server (denial of service).
Evidence: scenario "QLT-01 non-string card does not crash": `POST /api/checkout` with `card: 4111` gives "no response", and the next request fails too. Reproduced.
Recommendation: Validate types at the edge (400), check every `err`, and use promises plus a central error handler so nothing throws in a bare callback. (R08, R12)

### [CRITICAL] God class mixing routes, SQL, schema, seed and rules (ARC-01)
File: src/AppManager.js:4-139
Description: `AppManager` creates the connection, schema and seed, defines all 3 routes, runs every SQL statement and decides payments. There are no controllers, models or services.
Impact: Nothing can be tested or changed in isolation. Every other finding is harder to fix.
Evidence: confirmed by reading.
Recommendation: Split into config, database, models, services, controllers, routes and middlewares. (R05)

### [HIGH] Checkout lets anyone enroll as an existing user (SEC-06)
File: src/AppManager.js:40, src/AppManager.js:73-75
Description: If the e-mail already exists, the supplied password is never compared and the purchase is attached to that account.
Impact: Anyone who knows an e-mail can create enrollments and payments in someone else's name.
Evidence: scenario "SEC-06 checkout cannot enroll as existing user without password": wrong password got 200, expected 401. Reproduced.
Recommendation: For an existing e-mail, verify the password (401 otherwise). (R04)

### [HIGH] Delete leaves orphans and always answers success (DAT-03)
File: src/AppManager.js:131-137
Description: The user is deleted without removing their enrollments and payments; `err` is ignored and the response is 200 even when nothing was deleted (the message itself admits the dirty data).
Impact: Orphan rows; the report shows "Unknown" students; deleting a nonexistent id looks like success.
Evidence: scenarios "DAT-03 delete user leaves no orphans" (report contains "Unknown") and "DAT-03 delete nonexistent user is 404" (got 200). Reproduced.
Recommendation: Delete payments, enrollments and the user in one transaction; return 404 if the user does not exist. (R07, R09)

### [HIGH] Checkout writes are not atomic (DAT-01)
File: src/AppManager.js:50-57, src/AppManager.js:69
Description: The user, enrollment, payment and audit rows are four separate writes with no transaction. The user is also inserted before the payment is judged, so a denied card still leaves a new user. If the payment insert fails, the enrollment stays.
Impact: Half-written records and users created by failed purchases.
Evidence: confirmed by reading (the failing-write case is not reachable over HTTP with an in-memory DB).
Recommendation: Decide the payment first, then write user, enrollment, payment and audit in a single transaction. (R07)

### [HIGH] Business logic inside the HTTP handler (ARC-02)
File: src/AppManager.js:45-48, src/AppManager.js:66-72, src/AppManager.js:108-115
Description: Payment approval (`card` starts with "4"), user creation and report totals are computed inside route callbacks.
Impact: The rules cannot be reused or tested without HTTP.
Evidence: confirmed by reading.
Recommendation: Move them to `checkout.service` and `report.service`; controllers only translate HTTP. (R05)

### [HIGH] Callback pyramids with manual counters (ARC-06)
File: src/AppManager.js:37-77, src/AppManager.js:83-128
Description: Checkout nests 6 callback levels. The report counts `coursesPending` and `enrPending` by hand to know when to respond.
Impact: The report order depends on which query finishes first, and errors are easy to lose.
Evidence: confirmed by reading.
Recommendation: Promisify sqlite3 and use async/await with an `asyncHandler`. (R12)

### [HIGH] Mutable global cache and counter (ARC-03)
File: src/utils.js:9-15
Description: `globalCache` is a module variable written on every checkout and never read. `totalRevenue` is declared and never updated.
Impact: Unbounded growth per user and hidden shared state.
Evidence: confirmed by reading.
Recommendation: Remove it; if a cache is wanted, inject a bounded one. (R06)

### [MEDIUM] N+1 queries in the financial report (DAT-04)
File: src/AppManager.js:83-106
Description: One query per course, then per enrollment, then two more per enrollment (user and payment).
Impact: Query count grows with enrollments.
Evidence: confirmed by reading.
Recommendation: One JOIN query grouped in the model. (R11)

### [MEDIUM] Input validation is presence-only (DAT-06)
File: src/AppManager.js:29-35
Description: Fields only need to be truthy. No e-mail format, no type check, `c_id` is not validated, and the same user can buy the same course repeatedly.
Impact: Garbage in the database; repeated duplicate enrollments.
Evidence: confirmed by reading.
Recommendation: Shared validator for the checkout body and a duplicate-enrollment check. (R09)

### [MEDIUM] Database errors ignored or leaked as plain text (QLT-02)
File: src/AppManager.js:57-60, src/AppManager.js:133-135
Description: The audit-log write ignores `err` and still answers success; delete ignores `err`. Errors return unformatted strings instead of JSON.
Impact: Failed writes reported as success.
Evidence: confirmed by reading.
Recommendation: Propagate errors to a central handler. (R08)

### [MEDIUM] No central error handler (ARC-05)
File: src/app.js:5-10
Description: No error middleware is registered; malformed JSON returns Express's default HTML error with a stack trace.
Impact: Inconsistent errors and stack trace exposure.
Evidence: confirmed by reading.
Recommendation: `errorHandler(err, req, res, next)` returning JSON without a stack. (R08)

### [MEDIUM] E-mail has no UNIQUE constraint (DAT-03)
File: src/AppManager.js:12
Description: `users.email` is not unique; two concurrent checkouts can create duplicates.
Impact: Duplicate accounts break lookups by e-mail.
Evidence: confirmed by reading.
Recommendation: `UNIQUE` on `users.email` plus foreign keys. (R09)

### [LOW] console.log used as logging (QLT-06)
File: src/AppManager.js:45, src/app.js:13, src/utils.js:13
Description: Ad hoc logs, one of which leaks secrets (see SEC-09).
Impact: No levels or structure.
Evidence: confirmed by reading.
Recommendation: A small logger module. (R10)

### [LOW] Dead code and unused imports (QLT-04)
File: src/utils.js:10, src/utils.js:25, src/AppManager.js:2, src/utils.js:2,5
Description: `totalRevenue` is imported and unused. `dbUser` and `smtpUser` are never read. `globalCache` is exported and never imported.
Impact: Noise.
Evidence: confirmed by reading.
Recommendation: Delete. (R15)

### [LOW] Cryptic names and magic numbers (QLT-05)
File: src/AppManager.js:29-33, src/utils.js:19-22
Description: `u`, `e`, `p`, `cid`, `cc`; literals 10000, 10 and "123456". The body keys `usr/eml/pwd/c_id/card` are part of the contract and stay.
Impact: Readability.
Evidence: confirmed by reading.
Recommendation: Descriptive local names, constants for the literals. (R15)

## Deprecated APIs
No deprecated API usage found in the source (`Buffer.from` is the current form). `npm install` prints deprecation warnings for transitive dependencies of `sqlite3` (`inflight`, `glob@7`, `tar@6`, `rimraf@3`, among others); they are outside this code.

## Phase 3 plan
- Target structure:
  ```
  src/app.js, createApp.js
  src/config/index.js
  src/database/ (connection, schema, seed)
  src/models/ (user, course, enrollment, payment, audit-log)
  src/services/ (password, token, checkout, report, user)
  src/controllers/ (checkout, report, user, auth)
  src/routes/ (checkout, admin, users, auth)
  src/middlewares/ (auth, errorHandler, asyncHandler)
  .env.example, README.md
  ```
- Behavior changes:
  - `GET /api/admin/financial-report` and `DELETE /api/users/:id` require a bearer token of an admin (401/403 otherwise), obtained from a new `POST /api/auth/login` (SEC-06). The seed user becomes admin.
  - `POST /api/checkout` for an existing e-mail with a wrong password returns 401 (SEC-06).
  - `POST /api/checkout` with a non-string field returns 400 instead of crashing (QLT-01).
  - `DELETE /api/users/:id` removes the user's enrollments and payments and returns 404 for an unknown id (DAT-03).
  - Passwords are stored with scrypt; the default password `123456` goes away, so a new user must send `pwd` (SEC-04).
  - Secrets come from environment variables, with `PORT` defaulting to 3000. The app still starts with no variables set. Without `AUTH_SECRET` a random per-process one is generated, so tokens do not survive a restart (SEC-03).
- Out of scope: real payment gateway integration (the "starts with 4" rule stays as the simulated gateway), a persistent database (it remains in-memory), refresh tokens and roles beyond admin/user.

================================
Total: 20 findings
================================
