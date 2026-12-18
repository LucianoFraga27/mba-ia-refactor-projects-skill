# Projeto 3: servidor

```
SECRET_KEY is not set: using a random key, issued tokens stop working on restart
 * Serving Flask app 'app'
 * Debug mode: off
2026-12-18 00:40:23,489 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-18 00:40:23,489 INFO werkzeug: Press CTRL+C to quit
2026-12-18 00:40:30,795 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:40:30] "GET /tasks HTTP/1.1" 401 -
2026-12-18 00:40:31,207 INFO controllers.auth_controller: login ok user_id=1
2026-12-18 00:40:31,208 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:40:31] "POST /login HTTP/1.1" 200 -
2026-12-18 00:40:31,628 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:40:31] "GET /tasks HTTP/1.1" 200 -
2026-12-18 00:40:32,031 INFO controllers.user_controller: user created user_id=4
2026-12-18 00:40:32,031 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:40:32] "POST /users HTTP/1.1" 201 -
2026-12-18 00:40:32,335 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:40:32] "GET /reports/summary HTTP/1.1" 200 -
```

# Projeto 3: requisições

```
$ GET /tasks (anonimo)
{"error":"Token ausente ou inv\u00e1lido"}
 -> HTTP 401
$ POST /login (joao@email.com, seed)
{"message":"Login realizado com sucesso","token":"eyJpZCI6MX0.aySrLw.5eCYu57TerMxKaHckxI58-CYsyI","user":{"active":true,"created_at":"2026-12-18 03:40:20.599298","email":"joao@email.com","id":1,"name"
$ GET /tasks (com token)
HTTP 200
$ POST /users com role=admin (anonimo)
{"active":true,"created_at":"2026-12-18 03:40:32.024327","email":"eve@x.com","id":4,"name":"Eve","role":"user"}
 -> HTTP 201
$ GET /reports/summary (admin)
{"generated_at":"2026-12-18 03:40:32.308685","overdue":{"count":2,"tasks":[{"days_overdue":3,"due_date":"2026-12-15 03:40:20.622715","id":1,"title":"Implementar autentica\u00e7\u00e3o JWT"},{"days_ove
 -> HTTP 200
```
