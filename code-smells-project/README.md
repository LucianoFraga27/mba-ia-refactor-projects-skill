# code-smells-project

API de E-commerce em Python/Flask, refatorada para MVC.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo (senhas armazenadas com hash).

Nenhuma variável é obrigatória. Veja `.env.example` para a lista: `SECRET_KEY`, `HOST`, `PORT`, `DEBUG`, `DATABASE_PATH`, `CORS_ORIGINS`, `TOKEN_TTL_SECONDS`, `APP_ENV`. Sem `SECRET_KEY` uma chave aleatória é gerada a cada boot (os tokens deixam de valer ao reiniciar).

## Autenticação

`POST /login` com `{"email", "senha"}` devolve `dados.token`. Envie `Authorization: Bearer <token>` nas rotas protegidas.

- Públicas: `GET /produtos`, `/produtos/busca`, `/produtos/<id>`, `POST /usuarios`, `POST /login`, `/health`, `/`.
- Usuário logado: `POST /pedidos`, `GET /pedidos/usuario/<id>`, `GET /usuarios/<id>` (somente o próprio usuário ou admin).
- Admin: escrita em `/produtos`, `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status`, `GET /relatorios/vendas`, `POST /admin/reset-db`.

Usuário admin de exemplo: `admin@loja.com` (senha de exemplo no seed, em `src/database.py`).

## Estrutura

```
app.py                  # entrada
src/app.py              # create_app()
src/config/             # settings (ambiente) e constants
src/database.py         # conexão por requisição, schema e seed
src/models/             # persistência e regras (pedido: transações, estados)
src/controllers/        # casos de uso e validação
src/views/              # rotas (blueprints)
src/services/           # relatório e notificações
src/middlewares/        # autenticação e tratamento de erros
```
