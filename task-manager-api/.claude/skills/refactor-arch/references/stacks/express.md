# Stack: Node.js + Express

## Target structure

```
project/
├── package.json           # `npm start` keeps working
├── .env.example
└── src/
    ├── app.js             # entry point: createApp() + listen
    ├── createApp.js       # composition root
    ├── config/index.js
    ├── database/          # connection, schema, seed
    ├── models/            # <entity>.model.js
    ├── controllers/       # <resource>.controller.js
    ├── routes/            # <resource>.routes.js (the View)
    ├── services/          # payment, e-mail
    └── middlewares/       # errorHandler.js, auth.js
```

## Specifics

- **Port:** `Number(process.env.PORT) || 3000` in `config/index.js`, keeping the original port as
  the default.
- **Async in Express 4:** a rejection from an `async` handler does not reach the error handler by
  itself. Wrap the handlers:
  ```js
  const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
  ```
  In Express 5 this is native. Check the version in the lockfile.
- **Error handler:** four arguments `(err, req, res, next)`, registered after the routes. It also
  receives the `SyntaxError` from `express.json()`: answer 400 without a stack trace.
- **`sqlite3` with Promises:** wrap `get`, `all` and `run`. In `run`, `lastID` and `changes` are on
  the callback's `this`, so use `function`, not an arrow.
- **Transactions on a single connection:** serialize the `BEGIN ... COMMIT` blocks in a queue,
  otherwise two simultaneous requests enter each other's transaction.
- **Password and token:** native `crypto` (`scryptSync`, `createHmac`, `timingSafeEqual`), no new
  dependency.

## Commands for the scenarios

- `"start": ["node", "src/app.js"]` (or whatever `scripts.start` declares).
- Original code with a hardcoded port that does not read `PORT`: `"port": {"before": 3000, "after": null}`.
- An in-memory database does not accept `sql` steps: check effects over HTTP (a report, a GET).
- A scenario that crashes the original process shows up as `no response`. That is the expected
  evidence.
