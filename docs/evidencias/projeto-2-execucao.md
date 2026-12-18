# Projeto 2: servidor

```

> desafio-arquitetura-ia-boilerplate@1.0.0 start
> node src/app.js

2026-12-18T03:40:08.544Z [WARN] AUTH_SECRET não definido: usando um segredo aleatório (os tokens deixam de valer ao reiniciar)
2026-12-18T03:40:09.071Z [INFO] Frankenstein LMS rodando na porta 3000...
```

# Projeto 2: requisições

```
$ GET /api/admin/financial-report (anonimo)
{"error":"Token ausente ou inválido"} -> HTTP 401
$ POST /api/auth/login (admin do seed)
{"token":"eyJzdWIiOjEsInJvbGUiOiJhZG1pbiIsImV4cCI6MTc5NzU2OD
$ GET /api/admin/financial-report (admin)
[{"course":"Clean Architecture","revenue":997,"students":[{"student":"Leonan","paid":997}]},{"course":"Docker","revenue":0,"students":[]}] -> HTTP 200
$ POST /api/checkout com card numerico (derrubava o servidor)
{"error":"Bad Request"} -> HTTP 400
$ GET /api/admin/financial-report (servidor ainda vivo)
HTTP 200
```
