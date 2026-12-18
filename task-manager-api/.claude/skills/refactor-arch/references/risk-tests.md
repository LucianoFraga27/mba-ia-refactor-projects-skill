# Risk tests and verification scenarios

Reading the code finds suspects. This file says how to prove each one before the refactoring and
prove the fix afterwards, with the same scenario file.

## What to test, by type of risk

| Risk | How to provoke it | What marks the problem |
|---|---|---|
| Improper access | Call an administrative or destructive route without a credential; read another user's data | 200 |
| Privilege | Send `role`/`tipo`/`is_admin` on sign-up or edit | The role is stored |
| Injection | `' --` in the login; an apostrophe in a search | Login accepted; SQL error in the response |
| Leak | Read health, the user list, the login response; send broken JSON | Secret, password, hash or stack trace in the body |
| Wrong type | A number where text goes, text where a number goes, a wrong item in a list | 500 or the process exits |
| Limits | Zero, negative, fraction, only spaces, the same item repeated in a list | 2xx with impossible data |
| Reference | Create pointing to a nonexistent id; update or delete a nonexistent id | 2xx |
| Lifecycle | A forbidden transition; a transition that should have an effect (cancelling restores stock) | 2xx, or the database does not change |
| Failure midway | Make the second write fail (a trigger in SQLite), then send another request that commits | A half-written record remains |
| Time | Due date equal to today; a date without time | Item marked overdue too early |
| Aggregation | A report with cancelled or deleted records | They are included in the sum |

Every CRITICAL or HIGH finding that can be observed over HTTP or in the database gets a scenario.

## Two kinds of scenario

- **`contract`**: normal use. It is recorded against the original code (status and response fields)
  and must stay the same afterwards. Write at least one for **each endpoint**.
- **`fix`**: describes the **right** behavior in `expect`. Against the original code it must fail
  (that is the proof of the problem) and after the refactoring it must pass.

## Format of `scenarios.json`

```json
{
  "start": {
    "before": ["{python}", "-m", "flask", "--app", "app", "run", "-p", "{port}"],
    "after":  ["{python}", "app.py"]
  },
  "port": null,
  "env": {"before": {}, "after": {}},
  "setup": [],
  "scenarios": [
    {
      "name": "list products",
      "type": "contract",
      "steps": [{"http": {"path": "/products"}}]
    },
    {
      "name": "cancelling an order restores the stock",
      "type": "fix",
      "steps": [
        {"http": {"path": "/products/3"}},
        {"http": {"method": "POST", "path": "/orders",
                  "json": {"user_id": 2, "items": [{"product_id": 3, "quantity": 4}]}},
         "save": {"order": "data.id"}, "expect": {"status": 201}},
        {"http": {"method": "PUT", "path": "/orders/{order}/status", "json": {"status": "cancelled"}},
         "expect": {"status": 200}},
        {"sql": {"db": "app.db", "query": "SELECT stock FROM products WHERE id = 3"},
         "expect": [[30]]}
      ]
    }
  ]
}
```

### Plan fields

- `start`: the command as a **list of arguments**, the same on Windows, macOS and Linux. Either one
  list or `{"before": [...], "after": [...]}`. Placeholders: `{python}` (the Python of the work
  venv) and `{port}`. The `PORT` variable is also exported, and `NODE_PATH` points to the work
  `node_modules`.
- `port`: `null` picks a free port. Use a number only if the original code has a hardcoded port and
  accepts no other: `{"before": 3000, "after": null}`.
- `setup`: list of commands run before starting the app, e.g. `[["{python}", "seed.py"]]`.
- `env`: environment variables, per mode if needed.
- `boot_timeout`: seconds to wait for the port to open (default 30).

### Step fields

- `http`: `method` (default GET), `path`, `json` or `text`, `headers`.
- `save`: keeps a response field for the following steps, e.g. `{"token": "token"}`, used later as
  `"Bearer {token}"`.
- `expect`: `status` (number or list), `json` (dotted path → exact value), `without_fields` (fields
  that must not exist, e.g. `["data.[].password"]`), `not_contains` (texts that must not appear in
  the body).
- `sql`: runs a statement on the SQLite database **of the copy**; `expect` is compared with the
  returned rows.
- `only`: `"before"` or `"after"`, for a step that only makes sense in one mode. A step with
  `"only": "after"` is left out of the comparison, so a login can be inserted into an already
  recorded contract without recording it again.
- `changes`: only in a contract scenario, for a change **required by a finding**:
  `{"status": 401, "reason": "SEC-06: route now requires a token"}` or
  `{"removed_fields": ["data.[].password"], "reason": "SEC-05"}`. Without `reason` the test fails.

## Care

- Each scenario starts in a clean copy with a new process. Do not depend on another scenario.
- The database is not copied from the project. If the app creates the database only on the first
  request, do a GET before the first `sql` step.
- To test a failure in the middle of an operation:
  `CREATE TRIGGER boom BEFORE UPDATE OF stock ON products BEGIN SELECT RAISE(FAIL, 'simulated failure'); END`,
  then the request that must fail, `DROP TRIGGER boom`, any request that commits and, finally, a
  `SELECT COUNT(*)` checking that nothing was persisted.
- If the refactoring starts requiring a token, the contract scenario logs in with `save` and sends
  the header. The original code ignores the header, so the recording stays valid.
- Never change a scenario just to make it pass. If a contract broke without a finding that justifies
  it, the refactoring is wrong.
