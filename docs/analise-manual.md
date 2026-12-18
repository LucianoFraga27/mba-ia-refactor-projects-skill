# Análise Manual

Li o código dos três projetos e confirmei os problemas rodando cada aplicação numa cópia isolada, fora do repositório (Python 3.13.14 e Node 23.11.1, com as dependências declaradas). A coluna **Evidência** diz o que foi observado; onde está escrito *leitura*, o achado vem só do código.

A severidade segue a escala do enunciado: **CRITICAL** para falha grave de segurança ou de separação de responsabilidades, **HIGH** para violação forte de MVC/SOLID ou de regra de negócio, **MEDIUM** para duplicação, validação e performance, **LOW** para legibilidade.

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|:-:|:-:|:-:|:-:|:-:|
| 1. `code-smells-project` | 5 | 5 | 4 | 3 | 17 |
| 2. `ecommerce-api-legacy` | 5 | 4 | 3 | 3 | 15 |
| 3. `task-manager-api` | 4 | 3 | 6 | 3 | 16 |

## Projeto 1: `code-smells-project` (Python/Flask, e-commerce)

Monólito em 4 arquivos (~780 linhas), SQLite com SQL montado à mão, sem camada de serviço.

| ID | Severidade | Problema | Local | Por que é relevante | Evidência |
|---|---|---|---|---|---|
| P1-01 | CRITICAL | SQL Injection por concatenação de strings | `models.py:110`, `:127`, `:48`, `:58`, `:280`, `:291` | Qualquer entrada do cliente vira parte do comando SQL, inclusive no login. | `POST /login` com email `admin@loja.com' --` e senha `x` → 200, logado como admin. `GET /produtos/busca?q=O'Brien` → 500 com o erro de sintaxe do SQLite. |
| P1-02 | CRITICAL | Endpoint que executa SQL arbitrário | `app.py:59-78` | É acesso total ao banco para qualquer pessoa que alcance a API. | `POST /admin/query` anônimo com `SELECT email, senha FROM usuarios` → 200 com todas as senhas. |
| P1-03 | CRITICAL | Operações destrutivas e administrativas sem autenticação | `app.py:47-57`, `app.py:15-16,18,24,26` | Não existe controle de acesso: apagar o banco, listar usuários e alterar pedidos são operações públicas. | `POST /admin/reset-db` anônimo → 200; em seguida `GET /produtos` → lista vazia. |
| P1-04 | CRITICAL | Senhas em texto puro e devolvidas pela API | `database.py:76-78`, `models.py:83,99,128` | Um `GET` entrega credenciais prontas para uso. | `GET /usuarios` anônimo → 200 com o campo `senha` em claro, incluindo a do admin. |
| P1-05 | CRITICAL | `SECRET_KEY` hardcoded, exposta no health check, com debug ligado | `app.py:7-8,88`, `controllers.py:289` | A chave está no repositório e na resposta de uma rota pública; o debugger do Werkzeug fica ativo em `0.0.0.0`. | `GET /health` → campos `secret_key` com o valor real e `debug: true`. |
| P1-06 | HIGH | Pedido gravado sem controle de transação, sobre conexão global | `models.py:148-168`, `database.py:4-10` | Uma falha no meio não faz rollback, e o `commit` de *outra* requisição persiste o pedido pela metade. | Forcei uma falha na baixa de estoque → 500. Depois, um `POST /usuarios` qualquer → o pedido que falhou apareceu persistido (4 → 5 pedidos). |
| P1-07 | HIGH | Estoque validado item a item e quantidade sem validação | `models.py:139-146,163-166` | Permite vender o que não existe e gerar pedido com valor negativo. | Estoque 10, dois itens de 6 do mesmo produto → 201 e estoque `-2`. Quantidade `-5` → 201, total `-6499.50` e estoque subiu de 8 para 13. |
| P1-08 | HIGH | Status do pedido sem máquina de estados | `controllers.py:237-252`, `models.py:275-283` | Qualquer transição é aceita, o cancelamento não devolve estoque e pedido inexistente responde sucesso. | Cancelei um pedido → estoque continuou em 26; `cancelado` → `entregue` → 200; `PUT /pedidos/9999/status` → 200. |
| P1-09 | HIGH | Regra de negócio nas camadas erradas | `models.py:256-262`, `controllers.py:208-210,247-250` | Faixas de desconto vivem na camada de dados e notificações (simuladas com `print`) vivem no handler HTTP. Nenhuma das duas pode ser testada isoladamente. | Leitura. |
| P1-10 | HIGH | Integridade referencial não garantida | `models.py:133-151`, `models.py:65-70` | O banco não tem chaves estrangeiras e o código não compensa: há pedido sem dono e histórico que perde o produto. | `usuario_id: 99999` → 201. Após `DELETE /produtos/3`, o item do pedido antigo perde o nome e passa a "Desconhecido" (`models.py:196`). |
| P1-11 | MEDIUM | Queries N+1 (e código duplicado) na listagem de pedidos | `models.py:171-201`, `models.py:203-233` | Uma query por pedido e outra por item, em duas funções quase idênticas. | `GET /pedidos` com 4 pedidos → 10 `SELECT`s. |
| P1-12 | MEDIUM | Validação ausente ou divergente nas rotas | `controllers.py:43,87,121`, `controllers.py:52-54` x `:81-90` | Erro do cliente vira 500, e o update aceita o que o cadastro recusa. | `preco: "abc"` → 500; `preco_max=abc` → 500; `PUT /produtos/2` com `categoria: "nao-existe"` → 200. |
| P1-13 | MEDIUM | E-mail sem unicidade | `database.py:30`, `models.py:122-131` | O login passa a depender de qual linha o banco devolve primeiro. | `POST /usuarios` com `admin@loja.com`, que já existe → 201. |
| P1-14 | MEDIUM | Relatório de faturamento inclui pedidos cancelados | `models.py:239-243,272` | Faturamento, desconto e ticket médio saem errados. | Relatório com 1 pedido cancelado → ele continua somado em `faturamento_bruto`. |
| P1-15 | LOW | `except Exception` repetido devolvendo `str(e)`; `print` como log | `controllers.py:10-12,21-22,60-62` e demais handlers | Não há error handler central, e detalhes internos vazam para o cliente. | `near "Brien": syntax error` no corpo da resposta. |
| P1-16 | LOW | Magic numbers e listas soltas no código | `models.py:257-262`, `controllers.py:47,49,52,242` | Limites de desconto, tamanhos e valores válidos de categoria e status não têm nome nem fonte única. | Leitura. |
| P1-17 | LOW | Nomes ruins e imports sem uso | `controllers.py:14,56,64,98,136,160`, `models.py:2,187,191`, `database.py:2` | `id` sombreia a função nativa, `cursor2`/`cursor3` não dizem nada, `os` e `sqlite3` são importados à toa. | Leitura. |

## Projeto 2: `ecommerce-api-legacy` (Node.js/Express, LMS com checkout)

3 arquivos (~180 linhas). Uma classe, `AppManager`, cria o banco, faz o seed, registra as rotas e implementa a regra de negócio. 3 endpoints.

| ID | Severidade | Problema | Local | Por que é relevante | Evidência |
|---|---|---|---|---|---|
| P2-01 | CRITICAL | Uma requisição derruba o servidor | `AppManager.js:46` | A exceção é lançada dentro de um callback do SQLite, fora do alcance do Express. É negação de serviço com um único POST. | `POST /api/checkout` com `card` numérico → `TypeError: cc.startsWith is not a function`, processo encerrou com código 1; a chamada seguinte deu `ECONNREFUSED`. |
| P2-02 | CRITICAL | Credenciais de produção hardcoded | `utils.js:2-5` | Senha de banco e chave `live` do gateway de pagamento versionadas no Git. | Leitura. |
| P2-03 | CRITICAL | Número do cartão e chave do gateway no log | `AppManager.js:45` | Vaza dado de cartão (violação de PCI-DSS) e segredo para qualquer um com acesso aos logs. | Cada checkout imprimiu o cartão completo e a chave `pk_live`. |
| P2-04 | CRITICAL | "Hash" de senha caseiro | `utils.js:17-23` | O resultado depende só do começo da senha: não protege nada e colide trivialmente. | `abc`, `abz` e `ab-outra-senha-completamente-diferente` geram o mesmo valor, `YWYWYWYWYW`. |
| P2-05 | CRITICAL | God Class | `AppManager.js:4-139` | Schema, seed, roteamento, pagamento, persistência e relatório na mesma classe. É o exemplo de CRITICAL do próprio enunciado. | Leitura. |
| P2-06 | HIGH | Rotas administrativas sem autenticação | `AppManager.js:80`, `:131` | Faturamento e nomes de alunos são públicos, e qualquer um apaga usuários. | `GET /api/admin/financial-report` e `DELETE /api/users/1` anônimos → 200. |
| P2-07 | HIGH | Checkout em conta alheia, sem senha, e pagamento simulado | `AppManager.js:40,46,73-74` | Saber o e-mail basta para matricular em nome de outra pessoa, e a "aprovação" do pagamento é o texto começar com `4`. | E-mail do usuário do seed, sem `pwd` → 200. `card: "4-banana"` → 200. |
| P2-08 | HIGH | Fluxo de checkout sem transação nem idempotência | `AppManager.js:50-63,69-71` | Escritas soltas deixam estado parcial, e um retry do cliente duplica matrícula e cobrança. | Mesmo payload duas vezes → matrículas 2 e 3. Pagamento recusado → 400, mas o usuário já tinha sido criado. |
| P2-09 | HIGH | Exclusão deixa registros órfãos e não confere o resultado | `AppManager.js:131-136` | Matrículas e pagamentos ficam apontando para ninguém; o erro do banco é ignorado. | Após o delete, o relatório mostra `"student": "Unknown"`. `DELETE /api/users/9999` → 200. |
| P2-10 | MEDIUM | N+1 e callback hell no relatório financeiro | `AppManager.js:80-129` | Uma query por curso e duas por matrícula, coordenadas com contadores manuais; nenhum `err` interno é checado. | 2 cursos e 6 matrículas → 15 `SELECT`s. |
| P2-11 | MEDIUM | Validação fraca e senha padrão | `AppManager.js:35,68` | Só checa presença dos campos, e conta criada sem senha recebe uma senha conhecida. | Checkout sem `pwd` → 200, conta criada com o hash de `123456`. |
| P2-12 | MEDIUM | Sem middleware de erro | `app.js:5-10` | O handler padrão do Express responde em HTML com stack trace. | Corpo `{"usr":` → 400 com stack trace e o caminho absoluto do projeto no servidor. |
| P2-13 | LOW | Nomes de variáveis crípticos | `AppManager.js:29-33` | `u`, `e`, `p`, `cid`, `cc` obrigam a ler o código inteiro para saber o que é cada coisa. | Leitura. |
| P2-14 | LOW | Magic numbers e valores fixos | `utils.js:6,19,22`, `AppManager.js:46,68` | Porta, iterações, tamanho do hash, prefixo do cartão e senha padrão soltos no código. | Leitura. |
| P2-15 | LOW | Estado global e código morto | `utils.js:9-10,25`, `AppManager.js:2` | `globalCache` cresce e nunca é lido; `totalRevenue` é exportado, importado e nunca usado. | Leitura. |

## Projeto 3: `task-manager-api` (Python/Flask, gerenciador de tarefas)

Já tem `models/`, `routes/`, `services/` e `utils/` (~1.150 linhas), com Flask-SQLAlchemy. As pastas existem, mas a regra de negócio está nas rotas e não há camada de controller.

| ID | Severidade | Problema | Local | Por que é relevante | Evidência |
|---|---|---|---|---|---|
| P3-01 | CRITICAL | Escalada de privilégio por atribuição em massa | `user_routes.py:52,78`, `user_routes.py:119-122` | O campo `role` vem do cliente, tanto no cadastro quanto na edição. | `POST /users` anônimo com `role: "admin"` → 201 como admin. `PUT /users/2 {"role": "admin"}` anônimo → 200. |
| P3-02 | CRITICAL | Hash da senha exposto nas respostas | `models/user.py:21`, `user_routes.py:33,85,209` | O `to_dict()` serializa `password`, e ele sai na consulta, no cadastro, na edição e no login. | `GET /users/1` anônimo → campo `password` preenchido. |
| P3-03 | CRITICAL | Senhas com MD5 sem salt | `models/user.py:29,32` | MD5 é quebrável por tabela pronta; somado ao P3-02, entrega a senha. | O hash devolvido em `/users/1` é exatamente `md5("1234")`. |
| P3-04 | CRITICAL | Segredos hardcoded e debug em `0.0.0.0` | `app.py:13,34`, `services/notification_service.py:9-10` | `SECRET_KEY` e senha de SMTP versionadas, e debugger do Werkzeug exposto na rede. | Leitura. |
| P3-05 | HIGH | Autenticação de fachada | `user_routes.py:210`, `models/user.py:34` | O token é uma string previsível, nenhuma rota o valida e `is_admin()` nunca é chamado. | Login → `fake-jwt-token-1`. `GET /reports/summary` sem token → 200. `DELETE /users/3` sem token → 200. |
| P3-06 | HIGH | Regra de negócio presa nas rotas, sem controllers | `task_routes.py:11-63,85-154`, `report_routes.py:12-101` | As pastas sugerem camadas que não existem: validação, cálculo, serialização e persistência estão nos handlers. O cálculo de "atrasada" está reescrito 6 vezes, com `Task.is_overdue()` pronto e sem uso. | Leitura: `task_routes.py:30,71,283`, `report_routes.py:33,132`, `user_routes.py:171`. |
| P3-07 | HIGH | Task que vence hoje já nasce atrasada | `task_routes.py:136`, `models/task.py:52` e as cópias do P3-06 | A data sem hora vira meia-noite e é comparada com o horário atual: o dado de negócio principal sai errado. | `POST /tasks` com `due_date` de hoje → `GET` devolve `"overdue": true`. |
| P3-08 | MEDIUM | Queries N+1 | `task_routes.py:41-57`, `user_routes.py:22`, `report_routes.py:53-56,161-163` | O número de queries cresce com o de registros. | Com o seed: `/tasks` → 10 `SELECT`s, `/categories` → 6, `/reports/summary` → 19. |
| P3-09 | MEDIUM | Tipos não validados | `task_routes.py:96,113,142,261`, `user_routes.py:125` | Erro do cliente vira 500. | `priority: "alta"`, `title: 12345`, `tags: [1,2]`, `?priority=xyz` e `active: "false"` → 500. |
| P3-10 | MEDIUM | Valores inválidos aceitos e persistidos | `task_routes.py:93-114`, `report_routes.py:180` | Dado ruim entra no banco; `is_valid_color()` existe e não é usado. | `priority: 2.7` numa coluna inteira, título `"     "` e cor `"vermelho-escuro-demais"` → 201. |
| P3-11 | MEDIUM | APIs deprecated | `datetime.utcnow()` em models, rotas, service e seed; `Model.query.get()` em `task_routes.py:42,51,67,117,122,158,188,195,227` e outros | `utcnow()` é deprecated desde o Python 3.12 (usar `datetime.now(timezone.utc)`); `Query.get()` é legado no SQLAlchemy 2 (usar `db.session.get()`). | Rodando no 3.13: 74 `DeprecationWarning` e 20 `LegacyAPIWarning`. |
| P3-12 | MEDIUM | `except` genérico e erros fora do padrão | `task_routes.py:62,137,204,236`, `report_routes.py:186,207,221`, `report_routes.py:196-197` | O `except:` sem tipo esconde a causa, e sem error handler central parte dos erros sai em HTML numa API JSON. | `PUT /categories/1` sem corpo → 415 em HTML. |
| P3-13 | MEDIUM | Lógica duplicada e helpers ignorados | `utils/helpers.py:14-23,57-116`, `task_routes.py:296`, `report_routes.py:67,151`, `user_routes.py:61,106` | Percentual, regex de e-mail e validação de task são reimplementados à mão, com as funções prontas em `helpers.py`. | Leitura. |
| P3-14 | LOW | Imports sem uso | `app.py:7`, `task_routes.py:7`, `user_routes.py:6`, `report_routes.py:7-8`, `helpers.py:3-7` | Ruído, e sugere dependências que não existem. `marshmallow` e `requests` também estão no `requirements.txt` sem uso. | Leitura. |
| P3-15 | LOW | Magic numbers, com as constantes já definidas | `task_routes.py:96,99,113,182`, `user_routes.py:64,115` | `3`, `200`, `4` e `5` soltos, enquanto `helpers.py:110-116` declara `MIN_TITLE_LENGTH` e companhia. | Leitura. |
| P3-16 | LOW | Código morto e condicionais verbosas | `services/notification_service.py`, `models/task.py:38-60`, `models/user.py:34-38` | O `NotificationService` nunca é instanciado, e vários `if/else` só devolvem `True`/`False`. | Leitura. |

## O que a análise indica para a skill

1. **Ler não basta.** O pedido pela metade (P1-06), o crash do Node (P2-01) e o "vence hoje" (P3-07) só ficam evidentes executando. A Fase 2 deve sondar os endpoints com entradas hostis, e não só varrer o código.
2. **Ter pastas não é ter arquitetura.** O projeto 3 tem `models/` e `routes/` e ainda assim não tem controllers. A Fase 1 precisa classificar o grau de organização olhando onde a regra de negócio está, e não o nome dos diretórios.
3. **A Fase 3 precisa de um baseline.** Várias correções mudam o comportamento de propósito (remover `/admin/query`, exigir autenticação, devolver 400 no lugar de 500). Sem registrar como cada endpoint responde antes, não dá para separar mudança intencional de regressão.
4. **Os anti-patterns se repetem entre stacks.** Segredo no código, hash fraco, falta de autenticação, N+1, falta de transação e de error handler central aparecem em Python e em Node: o catálogo pode ser único, e só o playbook precisa de guias por stack.
