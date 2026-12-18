# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express, refatorada para MVC.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot. Nenhuma variável de ambiente é obrigatória; veja `.env.example`.

| Variável | Padrão | Uso |
|---|---|---|
| `PORT` | `3000` | Porta HTTP |
| `AUTH_SECRET` | aleatório a cada boot (com aviso no log) | Assina os tokens |
| `TOKEN_TTL_SECONDS` | `3600` | Validade do token |
| `SEED_ADMIN_PASSWORD` | `123` | Senha do admin do seed (`leonan@fullcycle.com.br`) |

## Autenticação

As rotas `GET /api/admin/financial-report` e `DELETE /api/users/:id` exigem um token de administrador:

```http
POST /api/auth/login
{ "email": "leonan@fullcycle.com.br", "password": "123" }
```

A resposta traz `{ "token": "..." }`; envie-o em `Authorization: Bearer <token>`.

## Estrutura

```
src/
├── app.js            # entrada: sobe o servidor
├── createApp.js      # composição das dependências
├── config/           # variáveis de ambiente e logger
├── database/         # conexão, schema e seed
├── models/           # acesso a dados
├── controllers/      # casos de uso
├── routes/           # rotas HTTP
├── services/         # senha, token, pagamento
└── middlewares/      # autenticação e tratamento de erros
```

Exemplos de requisições estão em `api.http`.
