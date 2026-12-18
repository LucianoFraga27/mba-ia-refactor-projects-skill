# Projeto 1: servidor

```
SECRET_KEY is not set: using a random key, issued tokens stop working on restart
 * Serving Flask app 'src.app'
 * Debug mode: off
2026-12-18 00:39:03,671 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-18 00:39:03,671 INFO werkzeug: Press CTRL+C to quit
2026-12-18 00:39:06,149 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:39:06] "GET /health HTTP/1.1" 200 -
2026-12-18 00:39:06,444 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:39:06] "GET /produtos HTTP/1.1" 200 -
2026-12-18 00:39:06,765 INFO src.controllers.usuario_controller: login failed
2026-12-18 00:39:06,765 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:39:06] "POST /login HTTP/1.1" 401 -
2026-12-18 00:39:07,072 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:39:07] "POST /admin/query HTTP/1.1" 404 -
2026-12-18 00:39:07,359 INFO werkzeug: 127.0.0.1 - - [18/Dec/2026 00:39:07] "GET /usuarios HTTP/1.1" 401 -
```

# Projeto 1: requisições

```
$ curl localhost:5000/health
{"ambiente":"producao","counts":{"pedidos":0,"produtos":10,"usuarios":3},"database":"connected","status":"ok","versao":"1.0.0"}

$ curl localhost:5000/produtos  (anonimo)
HTTP 200
$ POST /login com injecao SQL
{"erro":"Email ou senha inv\u00e1lidos","sucesso":false}
 -> HTTP 401
$ POST /admin/query (anonimo)
{"erro":"The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.","sucesso":false}
 -> HTTP 404
$ GET /usuarios (anonimo)
{"erro":"Autentica\u00e7\u00e3o necess\u00e1ria","sucesso":false}
 -> HTTP 401
```
