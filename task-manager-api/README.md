# task-manager-api

API de Task Manager em Python/Flask (usuários, tasks e categorias, com relatórios), organizada em MVC:

```
app.py                  # create_app() e ponto de entrada
config/settings.py      # configuração lida do ambiente
database.py
models/                 # user, task, category
controllers/            # casos de uso: auth, user, task, category, report
routes/                 # blueprints finos (a "view" da API)
services/               # integrações externas (e-mail)
middlewares/            # auth.py (token + admin), error_handler.py
utils/                  # constantes, validadores, tokens, erros, relógio
seed.py                 # dados de exemplo
```

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O `seed.py` popula o banco SQLite (`instance/tasks.db`) com usuários, categorias e tasks de exemplo; **rode-o antes do primeiro boot**, caso contrário não há usuários para fazer login.

Nenhuma variável é obrigatória (veja `.env.example`). As principais:

| Variável | Padrão | Para quê |
|---|---|---|
| `SECRET_KEY` | aleatória a cada boot | assina os tokens (defina para que sobrevivam a reinícios) |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | endereço do servidor |
| `DEBUG` | `false` | modo debug do Flask |
| `CORS_ORIGINS` | vazio | origens permitidas, separadas por vírgula |
| `TOKEN_MAX_AGE` | `28800` | validade do token, em segundos |
| `SMTP_USER` / `SMTP_PASSWORD` | vazio | habilitam o e-mail de task atribuída |

## Autenticação

`POST /login` com `{"email", "password"}` devolve um `token` assinado. Envie-o em todas as demais rotas:

```
Authorization: Bearer <token>
```

Públicas: `GET /`, `GET /health`, `POST /login`, `POST /users` (o cadastro sempre cria o papel `user`).
Somente admin: `GET /users`, `DELETE /users/<id>`, `DELETE /categories/<id>`, `GET /reports/summary`, alterar `role`/`active`.
Um usuário comum só acessa o próprio usuário, as próprias tasks (`/users/<id>/tasks`) e o próprio relatório.

Usuários do seed: `joao@email.com` / `1234` (admin), `maria@email.com` / `abcd` (user), `pedro@email.com` / `pass` (manager).
