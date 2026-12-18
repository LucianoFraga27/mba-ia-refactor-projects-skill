# Stack: Python + Flask

## Target structure

For a monolithic project:

```
project/
├── app.py                 # thin entry point; `python app.py` keeps working
├── requirements.txt
├── .env.example
└── src/
    ├── app.py             # create_app(): composition root
    ├── config/settings.py
    ├── database.py
    ├── models/            # <entity>_model.py
    ├── controllers/       # <resource>_controller.py
    ├── views/             # <resource>_routes.py (blueprints)
    ├── services/          # if there is an external integration
    └── middlewares/       # error_handler.py, auth.py
```

A project that already has `models/` and `routes/` at the root keeps those folders at the root and
gains `controllers/`, `middlewares/` and `config`. Do not move everything to `src/` for looks.

## Specifics

- **Entry point:**
  ```python
  from src.app import create_app
  from src.config.settings import Settings

  app = create_app()

  if __name__ == "__main__":
      app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
  ```
- **SQLite without an ORM:** per-request connection in `flask.g`, closed in `teardown_appcontext`.
  Table creation and seed run inside `create_app()`, with `app.app_context()`.
- **Flask-SQLAlchemy:** `db = SQLAlchemy()` in `database.py`, `db.init_app(app)` and `db.create_all()`
  inside the factory, never at import time. Scripts such as `seed.py` start using `create_app()`.
- **JSON body:** `request.get_json(silent=True)` and 400 if it is `None` or not an object.
- **Password:** `werkzeug.security` already ships with Flask.
- **Signed token:** `itsdangerous.URLSafeTimedSerializer` already ships with Flask.
- **Data already stored:** if the existing database has plain-text passwords or an old hash, plan
  the migration (convert at boot or on first login) so existing accounts are not locked out.

## Commands for the scenarios

- Original: `["{python}", "-m", "flask", "--app", "app", "run", "-p", "{port}"]`. Works even with a
  hardcoded port in the code, because `flask run` does not execute the `__main__` block.
- Refactored: `["{python}", "app.py"]`. Proves the documented command and that `PORT` is read.
- Seed: `"setup": [["{python}", "seed.py"]]`.
