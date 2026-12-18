# Refactoring playbook (Phase 3)

Recipes with before and after. Each framework's exact idiom is in `stacks/`. The examples use
generic names; keep the naming and language of the project you are refactoring.

Suggested order: R02 (config) → R05 and R06 (structure) → R01, R07, R09, R11, R13 (data) → R08
(errors) → R03 and R04 (access) → R10, R14, R15 (finishing).

## R01. Concatenated query → parameterized query
Fixes SEC-01.

```python
# before
cursor.execute("SELECT * FROM users WHERE email = '" + email + "'")
# after
cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
```
```js
// before
db.get(`SELECT * FROM users WHERE email = '${email}'`, cb);
// after
db.get("SELECT * FROM users WHERE email = ?", [email], cb);
```
In a dynamic filter, build only the fixed clauses and collect the values in a parameter list.

## R02. Hardcoded value → environment configuration
Fixes SEC-03, SEC-10, SEC-11.

```python
# before
app.config["SECRET_KEY"] = "some-key"
app.run(host="0.0.0.0", port=5000, debug=True)

# after — config/settings.py
class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = os.environ.get("DEBUG", "false").lower() == "true"
    CORS_ORIGINS = [o for o in os.environ.get("CORS_ORIGINS", "").split(",") if o]
```
A secret never has a literal default, but its absence does not block the boot: generate a random
one and log a warning, as in the example. Create a `.env.example` with the variable names. A route
that used to return configuration now returns only the service status.

## R03. Exposed or weak password → salted hash, out of the response
Fixes SEC-04, SEC-05.

```python
# before
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password}
def check_password(self, pwd):
    return self.password == hashlib.md5(pwd.encode()).hexdigest()

# after
from werkzeug.security import generate_password_hash, check_password_hash
def to_dict(self):
    return {"id": self.id, "email": self.email}
def check_password(self, pwd):
    return check_password_hash(self.password, pwd)
```
```js
// after, in Node, with no new dependency
const crypto = require("crypto");
function hashPassword(pwd) {
  const salt = crypto.randomBytes(16).toString("hex");
  return `${salt}:${crypto.scryptSync(pwd, salt, 64).toString("hex")}`;
}
function verifyPassword(pwd, stored) {
  const [salt, hash] = stored.split(":");
  return crypto.timingSafeEqual(Buffer.from(hash, "hex"), crypto.scryptSync(pwd, salt, 64));
}
```
Login stops comparing the password in SQL: it looks up by e-mail and verifies the hash. The seed
stores hashes, and the same sample passwords keep working.

## R04. Open route → removed or protected
Fixes SEC-02, SEC-06, SEC-07, SEC-08.

```python
# before
@app.post("/admin/query")
def query():
    cursor.execute(request.json["sql"])
# after: the route is deleted. There is no safe version of "run this SQL".
```
```python
# before
@bp.delete("/products/<int:id>")
def delete(id): ...

# after — middlewares/auth.py
def require_role(role):
    def decorator(view):
        @wraps(view)
        def protected(*args, **kwargs):
            user = user_from_token(request.headers.get("Authorization", ""))  # 401 if invalid
            if user["role"] != role:
                raise Forbidden()                                             # 403
            g.user = user
            return view(*args, **kwargs)
        return protected
    return decorator

@bp.delete("/products/<int:id>")
@require_role("admin")
def delete(id): ...
```
- Project with a login: the login starts returning, in a new field, a signed token with an expiry.
- Project without users: an administrative route requires a token from an environment variable,
  compared with `hmac.compare_digest` or `crypto.timingSafeEqual`, and stays closed if the variable
  does not exist.
- A user's resource: owner or admin only. Creating something on behalf of a user (`user_id` in the
  body) falls under this rule: it requires a token, and the id must be the token's, except for admin.
- Financial or management report: admin only.
- A role field in public sign-up is ignored; the server sets the default.

## R05. God file → layers
Fixes ARC-01, ARC-02, ARC-04, QLT-03.

```python
# before — controllers.py
def create_order():
    data = request.get_json()
    if not data.get("items"):
        return jsonify({"error": "no items"}), 400
    result = models.create_order(data["user_id"], data["items"])
    print("SENDING EMAIL: order created")
    return jsonify({"data": result}), 201

# after — views/order_routes.py (HTTP)
@bp.post("/orders")
def create():
    order = controller.create(json_body())
    return jsonify({"data": order}), 201

# after — controllers/order_controller.py (use case)
class OrderController:
    def __init__(self, orders, notifier):
        self.orders, self.notifier = orders, notifier

    def create(self, data):
        user_id, items = validate_order(data)
        order = self.orders.create(user_id, items)
        self.notifier.order_created(order)
        return order
```

## R06. Global state → per-request connection and injection
Fixes ARC-03.

```python
# before
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("app.db", check_same_thread=False)
    return db_connection

# after
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()          # registered in app.teardown_appcontext
```

## R07. Loose writes → one transaction
Fixes DAT-01.

```python
# before
cursor.execute(insert_order)
for item in items:
    cursor.execute(insert_item)
    cursor.execute(decrease_stock)
db.commit()

# after
with db:  # commit if everything passes, rollback on any exception
    order_id = db.execute(insert_order, params).lastrowid
    for product_id, quantity in quantities.items():
        cur = db.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?",
            (quantity, product_id, quantity))
        if cur.rowcount == 0:
            raise BusinessError("Insufficient stock")
    db.executemany(insert_item, rows)
```
The `stock >= ?` condition inside the `UPDATE` also closes the race between two purchases.

## R08. try/except in every handler → central error handler
Fixes ARC-05, QLT-01, QLT-02.

```python
# before, repeated in every function
except Exception as e:
    return jsonify({"error": str(e)}), 500

# after — middlewares/error_handler.py
class AppError(Exception):
    status = 400

class NotFound(AppError):
    status = 404

def register(app):
    @app.errorhandler(AppError)
    def known(error):
        return jsonify({"error": str(error)}), error.status

    @app.errorhandler(HTTPException)
    def http(error):
        return jsonify({"error": error.description}), error.code

    @app.errorhandler(Exception)
    def unexpected(error):
        app.logger.exception("unhandled error")
        return jsonify({"error": "Internal error"}), 500
```
Use the error envelope the project already returns.

## R09. Raw input → validation and invariants
Fixes DAT-02, DAT-03, DAT-06.

```python
# before
for item in items:
    if product["stock"] < item["quantity"]:
        return {"error": "insufficient stock"}

# after
def group_items(items):
    if not isinstance(items, list) or not items:
        raise AppError("An order needs at least 1 item")
    quantities = Counter()
    for item in items:
        qty = item.get("quantity") if isinstance(item, dict) else None
        if type(qty) is not int or qty <= 0:
            raise AppError("quantity must be an integer greater than zero")
        quantities[item["product_id"]] += qty   # the same product repeated adds up
    return quantities
```
Create and update use the same validator. A reference to another entity is checked before the insert.

## R10. print with sensitive data → logger without the data
Fixes SEC-09, QLT-06.

```js
// before
console.log(`Processing card ${cc} with key ${config.paymentGatewayKey}`);
// after
logger.info("processing payment", { course: courseId, cardLast4: String(cc).slice(-4) });
```
```python
# before
print("Login ok: " + email)
# after
logger.info("login ok user_id=%s", user["id"])
```

## R11. N+1 → JOIN or eager loading
Fixes DAT-04.

```python
# before
for order in orders:
    for item in find_items(order["id"]):
        item["product_name"] = find_product(item["product_id"])["name"]

# after — one query
rows = db.execute("""
    SELECT o.id, o.status, i.product_id, i.quantity, p.name AS product_name
      FROM orders o
      LEFT JOIN order_items i ON i.order_id = o.id
      LEFT JOIN products p ON p.id = i.product_id
     ORDER BY o.id""").fetchall()
```
```python
# with an ORM
db.session.scalars(db.select(Task).options(selectinload(Task.user), selectinload(Task.category)))
```

## R12. Nested callbacks → async/await
Fixes ARC-06, QLT-01.

```js
// before
db.get(courseSql, [id], (err, course) => {
  db.get(userSql, [email], (err, user) => {
    db.run(enrollSql, [user.id, id], function (err) { /* ... */ });
  });
});

// after
const get = (sql, p = []) =>
  new Promise((ok, fail) => db.get(sql, p, (e, row) => (e ? fail(e) : ok(row))));

async function enroll({ courseId, email }) {
  const course = await get(courseSql, [courseId]);
  if (!course) throw new NotFound("Course not found");
  const user = await get(userSql, [email]);
  // ...
}
```
In Express 4, an async handler must pass the error to `next`; see `stacks/express.md`.

## R13. Free-form status → state machine
Fixes DAT-05, DAT-07.

```python
# before
UPDATE orders SET status = :any_valid_value WHERE id = :id

# after
TRANSITIONS = {
    "pending":   {"approved", "cancelled"},
    "approved":  {"shipped", "cancelled"},
    "shipped":   {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}

def change_status(self, order, new):
    if new not in TRANSITIONS[order["status"]]:
        raise Conflict(f"Cannot go from {order['status']} to {new}")
    with self.db:
        self._save_status(order["id"], new)
        if new == "cancelled":
            self._restore_stock(order["id"])
```
Reports that add up values filter out the states that do not count.

## R14. Deprecated API → current equivalent
Fixes QLT-07.

```python
# before
created_at = db.Column(db.DateTime, default=datetime.utcnow)
task = Task.query.get(task_id)

# after
def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)  # keeps the format already stored

created_at = db.Column(db.DateTime, default=utc_now)
task = db.session.get(Task, task_id)
```

## R15. Noise → names, constants and nothing dead
Fixes QLT-04, QLT-05.

```python
# before
import os, sys, json, time
if revenue > 10000:
    discount = revenue * 0.1

# after
DISCOUNT_TIERS = [(10_000, 0.10), (5_000, 0.05), (1_000, 0.02)]

def discount_for(revenue):
    return next((revenue * rate for floor, rate in DISCOUNT_TIERS if revenue > floor), 0)
```
