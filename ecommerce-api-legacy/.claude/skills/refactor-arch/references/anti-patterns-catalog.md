# Anti-pattern catalog (Phase 2)

Organized in four areas: **SEC** security, **ARC** architecture, **DAT** data and business rules,
**QLT** quality. Each entry says how to detect it, its severity and which recipe in
`refactoring-playbook.md` fixes it.

Severity scale:

- **CRITICAL**: serious security or architecture flaw; prevents correct operation, exposes
  sensitive data or destroys the separation of responsibilities.
- **HIGH**: strong violation of MVC or SOLID, or a business rule that produces wrong data.
- **MEDIUM**: standardization, duplication, moderate performance, missing validation.
- **LOW**: readability, names, magic numbers.

How to use it:

- `scan.py` finds **signals**. A signal only becomes a finding after you read the code and confirm.
- Entries marked *reading only* have no automatic signal. They require reading the main files in
  full.
- One finding per problem. Ten concatenated queries are one finding with ten lines cited.
- You may change the default severity when the context justifies it; write the reason in the finding.

## Security

| Id | Anti-pattern | Severity | How to detect | Do not confuse with | Recipe |
|---|---|---|---|---|---|
| SEC-01 | SQL Injection | CRITICAL | An outside value enters the query text via `+`, f-string, `format` or template string | Placeholders (`?`, `%s`, `$1`) and ORM filters, which parameterize | R01 |
| SEC-02 | Executing a client-supplied command | CRITICAL | A route that receives SQL, code or a shell command and executes it | A search endpoint with fixed filters | R04 |
| SEC-03 | Secret in the code or in a response | CRITICAL | Literal `SECRET_KEY`, password, API key; a health or config route that returns a secret | A field name or placeholder with no real value | R02 |
| SEC-04 | Plain-text or weakly hashed password | CRITICAL | Password stored as received; MD5/SHA1 without salt; base64; home-made function | SHA used as a file checksum | R03 |
| SEC-05 | Credential in an API response | CRITICAL | `password`/`senha`/hash inside a response dict or a `to_dict` | A password field read from the request | R03 |
| SEC-06 | Sensitive route without authentication | CRITICAL if it deletes data or is administrative; HIGH if it reads or changes other people's data | *Reading only.* Go through **every** route, one by one, with two questions: (1) what can an anonymous caller see or do here? A financial or management report counts, even if it is a GET; (2) does the route act on behalf of a user whose id comes from the client (body, query or URL)? If so, what guarantees it is them? | Routes that are public by nature: catalog, health, login, sign-up | R04 |
| SEC-07 | Fake authentication | HIGH | Fixed token or one derived from the id; token issued and never validated; an `is_admin` function with no caller | A signed token checked in a middleware | R04 |
| SEC-08 | Privilege escalation by mass assignment | CRITICAL | `role`, `tipo`, `is_admin` read from the body and stored on the user | A role changed in a route that already requires admin | R04 |
| SEC-09 | Sensitive data in logs | CRITICAL for card, password, key or token; LOW for e-mail | Those values interpolated into `print`, `console.log` or a logger | A log with only the id | R10 |
| SEC-10 | Debug on or server exposed | HIGH | Hardcoded `debug=True`, hardcoded `host="0.0.0.0"`, stack trace in the response | A value read from the environment with a safe default | R02 |
| SEC-11 | Unrestricted CORS | MEDIUM | `CORS(app)` or `cors()` without origins | Origins coming from configuration | R02 |

## Architecture

| Id | Anti-pattern | Severity | How to detect | Do not confuse with | Recipe |
|---|---|---|---|---|---|
| ARC-01 | God class or god file | CRITICAL | *Reading only.* One file or class with routes + SQL + logic, or with several domains | A long file with a single responsibility | R05 |
| ARC-02 | Business logic in the wrong layer | HIGH | *Reading only.* Computation or decision inside the HTTP handler; a discount or policy inside the query function; layer folders with no controller | Format validation at the edge | R05 |
| ARC-03 | Mutable global state | HIGH | Connection, cache or counter in a module variable mutated by requests | A module constant | R06 |
| ARC-04 | External effect coupled to the handler | MEDIUM | E-mail, SMS or push fired (or simulated with `print`) in the middle of the route; a service that exists and nobody calls | A call to an injected service | R05 |
| ARC-05 | No central error handling | MEDIUM | The same `try/except` in every handler; HTML errors in a JSON API; no error handler registered | A specific `except` with its own handling | R08 |
| ARC-06 | Nested callbacks | HIGH | Three or more callback levels in the business flow; manual counters to wait for responses | An isolated callback | R12 |

## Data and business rules

| Id | Anti-pattern | Severity | How to detect | Do not confuse with | Recipe |
|---|---|---|---|---|---|
| DAT-01 | Multiple writes without a transaction | HIGH | *Reading only.* Two or more `INSERT/UPDATE` of the same use case with no rollback on error; watch for a shared connection, where another request's `commit` persists what was left pending | A single write | R07 |
| DAT-02 | Business invariant not enforced | HIGH | *Reading only.* Stock checked item by item instead of by total; negative quantity accepted; a date without time compared to "now" | A rule enforced by a constraint | R09 |
| DAT-03 | Broken referential integrity | HIGH for orphans; MEDIUM for missing uniqueness | *Reading only.* Inserts without checking that the reference exists; deletes the parent and leaves the children; e-mail without `UNIQUE`; `DELETE` of a nonexistent id answers success | Configured cascade delete | R09 |
| DAT-04 | N+1 query | MEDIUM | A query inside a loop; a lazy relation accessed in a loop | A loop over data already loaded | R11 |
| DAT-05 | State without a state machine | HIGH | *Reading only.* Status set to any value without looking at the current one; the effect of the transition does not happen (cancelling does not restore stock) | A status field with no lifecycle | R13 |
| DAT-06 | Input without type or range validation | MEDIUM | A comparison or string method applied directly to the received value; presence-only checks; create and update validate differently | A shared validator | R09 |
| DAT-07 | Aggregation that counts what it should not | MEDIUM | *Reading only.* Open every report, dashboard or statistic and read the `SUM`s, `COUNT`s and averages: does a cancelled, refused, refunded or deleted record enter revenue or average ticket? Confirm with a scenario: create, cancel, read the report | A count by status, which shows the cancelled ones on purpose | R13 |

## Quality

| Id | Anti-pattern | Severity | How to detect | Do not confuse with | Recipe |
|---|---|---|---|---|---|
| QLT-01 | One input crashes the process | CRITICAL | *Reading only.* In Node, an exception thrown inside an async callback; `err` ignored and the result used | An exception caught by the framework (becomes a 500) | R08, R12 |
| QLT-02 | Error swallowed or leaked | LOW; MEDIUM if it hides a write failure | Bare `except:`; `str(e)` returned to the client | Logging the error with a generic response | R08 |
| QLT-03 | Duplicated logic | MEDIUM | Same rule or serialization copied; a ready helper reimplemented | Similar code with different purposes | R05 |
| QLT-04 | Dead code and unused imports | LOW | Import with no reference; function or module with no caller; dependency never imported | A symbol re-exported on purpose | R15 |
| QLT-05 | Bad names and magic numbers | LOW | One-letter variables in the main flow; `id` shadowing a builtin; literal limits and rates | A field name from the API contract, which cannot change | R15 |
| QLT-06 | `print` as logging | LOW | `print` or `console.log` in application code | Output of a CLI script | R10 |
| QLT-07 | Deprecated API | MEDIUM; HIGH if already removed in the version in use | Table below, plus interpreter warnings | An old API that is not deprecated | R14 |

## Deprecated APIs and their modern equivalents

| Usage | Status | Replace with |
|---|---|---|
| `datetime.utcnow()` | Deprecated since Python 3.12 | `datetime.now(timezone.utc)` |
| `datetime.utcfromtimestamp(t)` | Deprecated since Python 3.12 | `datetime.fromtimestamp(t, timezone.utc)` |
| `Model.query.get(id)` | Legacy in SQLAlchemy 2.0 | `db.session.get(Model, id)` |
| `Model.query.get_or_404(id)` | Legacy in Flask-SQLAlchemy 3 | `db.get_or_404(Model, id)` |
| `@app.before_first_request` | Removed in Flask 2.3 | Initialization in the factory |
| `app.json_encoder` | Removed in Flask 2.3 | `app.json` with a `JSONProvider` |
| `new Buffer(x)` | Deprecated in Node (DEP0005) | `Buffer.from(x)` or `Buffer.alloc(n)` |
| `url.parse(x)` | Deprecated in Node | `new URL(x)` |
| `fs.exists()` | Deprecated in Node | `fs.existsSync()` or `fs.promises.access()` |
| `crypto.createCipher()` | Removed in Node 22 | `crypto.createCipheriv()` |
| `app.del()`, `req.param()` | Removed in Express 5 | `app.delete()`, `req.params` / `req.query` / `req.body` |

The table is not exhaustive. If the project uses another library, check the deprecation warnings
when running it and the documentation of the declared version. If there is no usage at all, write
that in the report.
