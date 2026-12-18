# Criação de Skills — Refatoração Arquitetural Automatizada

Ao longo do curso você aprendeu o que são Skills e como elas permitem que um agente de IA atue como um especialista em tarefas específicas. Agora imagine o seguinte cenário: você herdou 3 projetos legados com problemas de arquitetura, segurança e qualidade de código. Revisar e corrigir tudo manualmente levaria dias.

Neste desafio, você vai criar uma Skill que automatiza esse processo — analisando, auditando e refatorando qualquer projeto para o padrão MVC, independente da tecnologia.

## Objetivo

Você deve entregar uma Skill capaz de:

- Analisar uma codebase detectando linguagem, framework e arquitetura atual
- Identificar anti-patterns e code smells, classificando por severidade com arquivo e linha exatos
- Gerar um relatório de auditoria estruturado com todos os achados
- Refatorar o projeto para o padrão MVC (Model-View-Controller), eliminando os problemas encontrados
- Validar o resultado garantindo que a aplicação continua funcionando após as mudanças

A skill deve ser agnóstica de tecnologia, funcionando com diferentes linguagens e frameworks.

## Contexto

### Definição de Severidades

Para padronizar a sua auditoria e os relatórios gerados pela IA, utilize a seguinte escala de classificação baseada em problemas de MVC e SOLID:

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### Exemplo de Uso no CLI

```bash
# Executar a skill no projeto com problemas
cd code-smells-project
claude "/refactor-arch"
```

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:      Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~800 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 2 | LOW: 3

## Findings

### [CRITICAL] God Class / God Method
File: models.py:1-350
Description: Arquivo único contém toda lógica de negócio, queries SQL, validação e formatação para 4 domínios diferentes.
Impact: Impossível testar em isolamento, qualquer mudança afeta tudo.
Recommendation: Separar em models e controllers por domínio.

### [CRITICAL] Hardcoded Credentials
File: app.py:8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123'
...

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

```
[... refatoração executada ...]

================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
src/
├── config/settings.py
├── models/
│   ├── produto_model.py
│   └── usuario_model.py
├── views/
│   └── routes.py
├── controllers/
│   ├── produto_controller.py
│   └── pedido_controller.py
├── middlewares/error_handler.py
└── app.py (composition root)

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

## Tecnologias obrigatórias

- **Ferramenta:** uma das três opções abaixo (não são aceitas outras ferramentas):
  - Claude Code
  - Gemini CLI
  - OpenAI Codex
- **Recurso:** Custom Skills (ou o equivalente na ferramenta escolhida)
- **Formato dos arquivos de referência:** Markdown
- **Projetos-alvo:** Python/Flask (2 projetos) e Node.js/Express (1 projeto) (fornecidos no repositório base)

> **Nota sobre a ferramenta:** Os exemplos deste documento usam o Claude Code (`.claude/skills/`) como referência, pois é a ferramenta utilizada no curso. Se você optar por Gemini CLI ou Codex, adapte o nome da pasta e o comando de invocação conforme a convenção dela — o conceito de skill e a estrutura interna (SKILL.md + arquivos de referência) permanecem os mesmos.

## Requisitos

### 1. Análise Manual dos Projetos

Antes de criar a skill, você deve entender os problemas que ela vai resolver.

**Tarefas:**

- Analisar o projeto `code-smells-project/` (Python/Flask — API de E-commerce)
- Analisar o projeto `ecommerce-api-legacy/` (Node.js/Express — LMS API com fluxo de checkout)
- Analisar o projeto `task-manager-api/` (Python/Flask — API de Task Manager)

Para cada projeto, identificar e documentar no mínimo 5 problemas, incluindo pelo menos:

- 1 de severidade CRITICAL ou HIGH
- 2 de severidade MEDIUM
- 2 de severidade LOW

Documentar os achados na seção "Análise Manual" do seu `README.md`

> **Dica:** Não precisa encontrar todos os problemas — foque nos que têm maior impacto arquitetural. Use os projetos como insumo para entender quais padrões sua skill precisa detectar.

> **Por que 3 projetos?** Dois são Python/Flask (com níveis de organização diferentes) e um é Node.js/Express. Sua skill precisa funcionar nos 3 para provar que é verdadeiramente agnóstica de tecnologia — lidando tanto com código completamente desestruturado quanto com projetos que já possuem alguma separação de camadas.

### 2. Criação da Skill

Agora que você conhece os problemas, crie uma skill que os detecte, gere um relatório de auditoria e corrija automaticamente.

**Tarefas:**

Criar a skill dentro do projeto `code-smells-project/` e implementar o SKILL.md com 3 fases sequenciais:

- **Fase 1 — Análise:** Detectar stack, mapear arquitetura atual, imprimir resumo
- **Fase 2 — Auditoria:** Cruzar código contra catálogo de anti-patterns, gerar relatório, pedir confirmação
- **Fase 3 — Refatoração:** Reestruturar para o padrão MVC, validar que funciona

Criar arquivos de referência em Markdown que forneçam à skill o conhecimento necessário para executar as 3 fases. Os arquivos devem cobrir **obrigatoriamente** as seguintes áreas de conhecimento:

| Área de conhecimento | O que deve conter |
|---|---|
| Análise de projeto | Heurísticas para detecção de linguagem, framework, banco de dados e mapeamento de arquitetura |
| Catálogo de anti-patterns | Anti-patterns com sinais de detecção e classificação de severidade |
| Template de relatório | Formato padronizado do relatório de auditoria (Fase 2) |
| Guidelines de arquitetura | Regras do padrão MVC alvo (camadas Models, Views/Routes e Controllers, responsabilidades de cada uma) |
| Playbook de refatoração | Padrões concretos de transformação para cada anti-pattern (com exemplos de código) |

> **Nota:** Você tem liberdade para organizar os arquivos de referência como preferir — pode usar os nomes e a quantidade de arquivos que fizer sentido para sua skill. O importante é que todas as 5 áreas de conhecimento estejam cobertas. O nome da skill (`refactor-arch`) e o arquivo `SKILL.md` são obrigatórios e não devem ser alterados. O path da skill segue a convenção da ferramenta escolhida (no Claude Code, por exemplo, é `.claude/skills/refactor-arch/`).

**Requisitos da skill:**

- Deve ser agnóstica de tecnologia — deve funcionar corretamente nos 3 projetos fornecidos, independente da stack ou nível de organização
- O catálogo de anti-patterns deve conter no mínimo 8 anti-patterns com severidade distribuída (CRITICAL, HIGH, MEDIUM, LOW)
- O catálogo deve incluir detecção de APIs deprecated — identificar uso de APIs obsoletas e recomendar o equivalente moderno
- O playbook deve ter no mínimo 8 padrões de transformação com exemplos de código antes/depois
- A Fase 2 deve pausar e pedir confirmação antes de modificar qualquer arquivo
- A Fase 3 deve validar o resultado (boot da aplicação + endpoints funcionando)

### 3. Execução da Skill

Execute sua skill nos 3 projetos e valide que ela funciona em todas as stacks.

#### Projeto 1 — code-smells-project (Python/Flask)

Invocar a skill no Claude Code:

```bash
claude "/refactor-arch"
```

> **Nota:** O comando acima é o exemplo com Claude Code. Se você estiver usando Gemini CLI ou Codex, utilize o comando equivalente para invocar uma skill na sua ferramenta.

- Verificar que a Fase 1 detecta corretamente a stack e imprime o resumo
- Verificar que a Fase 2 encontra no mínimo 5 dos problemas documentados na sua análise manual
- Confirmar a execução da Fase 3
- Verificar que a Fase 3:
  - Cria a estrutura de diretórios baseada em MVC
  - A aplicação inicia sem erros
  - Os endpoints originais continuam respondendo
- Salvar o relatório de auditoria (output da Fase 2) em `reports/audit-project-1.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 2 — ecommerce-api-legacy (Node.js/Express)

Prove que sua skill é reutilizável em outro projeto de backend, mas com stack diferente.

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `ecommerce-api-legacy/`
- Invocar a skill:

```bash
cd ../ecommerce-api-legacy
claude "/refactor-arch"
```

- Verificar que as 3 fases executam corretamente neste projeto
- Salvar o relatório em `reports/audit-project-2.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 3 — task-manager-api (Python/Flask)

Agora o teste com um projeto Python/Flask que já possui alguma organização de camadas (models, routes, services, utils).

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `task-manager-api/`
- Invocar a skill:

```bash
cd ../task-manager-api
claude "/refactor-arch"
```

- Verificar que:
  - A Fase 1 detecta corretamente Python/Flask como stack e identifica o domínio de Task Manager
  - A Fase 2 identifica problemas mesmo em um projeto parcialmente organizado
  - A Fase 3 melhora a estrutura sem quebrar a aplicação (todos os endpoints devem continuar respondendo)
- Salvar o relatório em `reports/audit-project-3.md`
- Commitar o código refatorado do projeto no repositório

> **Nota:** Este projeto já possui alguma separação de camadas, mas isso não significa que a arquitetura está adequada. A skill deve identificar tanto problemas de código (segurança, performance, qualidade) quanto oportunidades de melhoria arquitetural. Se houver mudanças estruturais necessárias, a skill deve propô-las e executá-las.

#### Validação

Para cada projeto refatorado, valide o seguinte checklist:

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [ ] Linguagem detectada corretamente
- [ ] Framework detectado corretamente
- [ ] Domínio da aplicação descrito corretamente
- [ ] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [ ] Relatório segue o template definido nos arquivos de referência
- [ ] Cada finding tem arquivo e linhas exatos
- [ ] Findings ordenados por severidade (CRITICAL → LOW)
- [ ] Mínimo de 5 findings identificados
- [ ] Detecção de APIs deprecated incluída (se aplicável)
- [ ] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [ ] Estrutura de diretórios segue padrão MVC
- [ ] Configuração extraída para módulo de config (sem hardcoded)
- [ ] Models criados para abstrair dados
- [ ] Views/Routes separadas para visualização ou roteamento
- [ ] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação inicia sem erros
- [ ] Endpoints originais respondem corretamente
```

> **Dica:** Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Entregável

Repositório público no GitHub (fork do repositório base) contendo:

- Skill completa em `.claude/skills/refactor-arch/` (dentro dos 3 projetos)
- Código refatorado dos 3 projetos (resultado da execução da Fase 3, commitado no repositório)
- Relatórios de auditoria em `reports/` (3 arquivos)
- `README.md` atualizado

### Estrutura do repositório

Faça um fork do repositório base contendo os três projetos com code smells.

> **Nota:** A estrutura abaixo usa Claude Code como exemplo (`.claude/skills/`). Se estiver usando outra ferramenta, adapte os caminhos conforme a convenção dela.

```
desafio-skills/
├── README.md                              # Sua documentação
│
├── code-smells-project/                   # Projeto 1 — Python/Flask (API de E-commerce)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← SUA SKILL AQUI
│   │           ├── SKILL.md
│   │           └── (arquivos de referência)
│   ├── app.py
│   ├── controllers.py
│   ├── models.py
│   ├── database.py
│   └── requirements.txt
│
├── ecommerce-api-legacy/                  # Projeto 2 — Node.js/Express (LMS API com checkout)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── src/
│   │   ├── app.js
│   │   ├── AppManager.js
│   │   └── utils.js
│   ├── api.http
│   └── package.json
│
├── task-manager-api/                      # Projeto 3 — Python/Flask (API de Task Manager)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── app.py
│   ├── database.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
│
└── reports/                               # Relatórios gerados
    ├── audit-project-1.md                 # Saída da Fase 2 no projeto 1
    ├── audit-project-2.md                 # Saída da Fase 2 no projeto 2
    └── audit-project-3.md                 # Saída da Fase 2 no projeto 3
```

**O que você vai criar:**

- `.claude/skills/refactor-arch/` — A skill completa (SKILL.md + arquivos de referência)
- Código refatorado dos 3 projetos — resultado da execução da Fase 3, commitado no repositório
- `reports/audit-project-{1,2,3}.md` — Relatório de auditoria de cada projeto
- `README.md` — Documentação do seu processo

**O que já vem pronto:**

- `code-smells-project/` — API de E-commerce Python/Flask com code smells intencionais
- `ecommerce-api-legacy/` — LMS API Node.js/Express (com fluxo de checkout) e problemas de implementação
- `task-manager-api/` — API de Task Manager Python/Flask com organização parcial e problemas de segurança/qualidade

> **Dica:** Cada projeto contém problemas intencionais de diferentes severidades (CRITICAL, HIGH, MEDIUM, LOW), incluindo falhas de segurança, violações arquiteturais e problemas de qualidade de código. Parte do desafio é identificá-los por conta própria através da análise manual do código.

### README.md deve conter

**A) Seção "Análise Manual":**

- Lista dos problemas identificados manualmente em cada projeto
- Classificação por severidade
- Justificativa de por que cada problema é relevante

**B) Seção "Construção da Skill":**

- Decisões de design: como estruturou o SKILL.md e os arquivos de referência
- Quais anti-patterns incluiu no catálogo e por quê
- Como garantiu que a skill é agnóstica de tecnologia
- Desafios encontrados e como resolveu

**C) Seção "Resultados":**

- Resumo dos relatórios de auditoria dos 3 projetos (quantos findings por severidade em cada)
- Comparação antes/depois da estrutura de cada projeto
- Checklist de validação preenchido para cada projeto
- Screenshots ou logs mostrando as aplicações rodando após refatoração
- Observações sobre como a skill se comportou em stacks diferentes

**D) Seção "Como Executar":**

- Pré-requisitos (a ferramenta escolhida — Claude Code, Gemini CLI ou Codex — instalada e configurada)
- Comandos para executar a skill em cada projeto
- Como validar que a refatoração funcionou

### Ordem de execução sugerida

**1. Analisar os projetos manualmente**

Leia o código dos três projetos e documente os problemas encontrados.

**2. Criar a skill**

Escreva o SKILL.md e os arquivos de referência.

**3. Executar nos 3 projetos**

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Salve a saída da Fase 2 de cada projeto em `reports/audit-project-{1,2,3}.md`.

**4. Iterar**

Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Critérios de Aceite

A skill deve atingir os seguintes mínimos em **todos os 3 projetos**:

| Critério | Requisito |
|---|---|
| Fase 1 detecta stack corretamente | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 encontra >= 5 findings | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 inclui pelo menos 1 CRITICAL ou HIGH | OBRIGATÓRIO (3/3 projetos) |
| Fase 3 aplicação funciona após refatoração | OBRIGATÓRIO (3/3 projetos) |

**IMPORTANTE:** Todos os critérios devem ser atingidos nos 3 projetos, não apenas em um!

> **Sobre o projeto 3 (task-manager-api):** Este projeto já possui alguma organização. "aplicação funciona" significa que a API inicia sem erros e todos os endpoints continuam respondendo corretamente.

## Referências

- [Claude Code: Skills](https://docs.anthropic.com/en/docs/claude-code/skills) — Documentação oficial sobre como criar e estruturar Skills
- [Claude Code: Overview](https://docs.anthropic.com/en/docs/claude-code/overview) — Visão geral do Claude Code e suas capacidades
- [The Complete Guide to Building Skills for Claude (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) — Guia completo da Anthropic sobre construção de Skills
- [Equipping Agents for the Real World with Agent Skills](https://claude.com/blog/equipping-agents-for-the-real-world-with-agent-skills) — Blog oficial da Anthropic sobre Agent Skills

---

## Dicas Finais

- **Comece pela análise manual** — entender os problemas profundamente é essencial para criar uma skill que os detecte.
- **O SKILL.md é um prompt** — ele instrui o agente sobre o que fazer, enquanto os arquivos de referência fornecem o conhecimento de domínio.
- **Seja específico nos sinais de detecção** — "código ruim" não ajuda; "query SQL dentro de loop for" é acionável.
- **Teste incrementalmente** — não tente criar a skill perfeita de primeira.
- **A skill deve ser copiável** — se ela só funciona em um projeto específico, está acoplada demais. Teste nos 3 projetos para validar.
- **Projetos diferentes exigem adaptação** — a Fase 3 de um projeto já parcialmente organizado não vai ter as mesmas transformações de um monolito. Sua skill deve se adaptar ao contexto.
- **Pedir confirmação na Fase 2 é obrigatório** — o humano deve revisar o relatório antes de qualquer modificação.
- **Consulte as referências do curso** — revise a documentação oficial da ferramenta escolhida e os materiais das aulas para relembrar a estrutura e anatomia de uma skill.
---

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

---

# Construção da Skill

A skill se chama `refactor-arch`. Ela fica em `.claude/skills/refactor-arch/` dentro de cada um dos três projetos, e as três cópias são idênticas byte a byte. Escrevi a skill em inglês (os títulos e rótulos de saída do enunciado já são em inglês); ela responde e escreve a prosa dos relatórios no idioma do usuário.

## Decisões de design

**O `SKILL.md` é só o roteiro; o conhecimento fica nas referências.** Ele tem 145 linhas e diz o que fazer em cada fase, em que ordem, e qual referência ler *quando chegar lá* (carregamento sob demanda: a Fase 1 não paga o custo de ler o playbook de 371 linhas).

```
.claude/skills/refactor-arch/
├── SKILL.md                      # as 3 fases, regras, pausa obrigatória
├── references/
│   ├── project-analysis.md       # Fase 1: como detectar linguagem, framework, domínio, grau de organização
│   ├── anti-patterns-catalog.md  # Fase 2: 31 anti-patterns com sinal de detecção e severidade
│   ├── report-template.md        # Fase 2: formato exato do relatório
│   ├── risk-tests.md             # Fase 2: como sondar cada anti-pattern executando a aplicação
│   ├── mvc-architecture.md       # Fase 3: estrutura alvo, independente de linguagem
│   ├── refactoring-playbook.md   # Fase 3: 15 transformações (R01–R15) com antes/depois
│   └── stacks/{flask,express,other}.md
└── scripts/
    ├── map_project.py            # fatos da Fase 1 (arquivos, linhas, dependências, entry point)
    ├── scan.py                   # sinais de anti-pattern com arquivo:linha
    └── verify.py                 # sobe a aplicação numa cópia, roda cenários, compara antes/depois
```

**Três fases com um freio de verdade.** A Fase 1 e a 2 não alteram nenhum arquivo do projeto (tudo que precisa ser criado vai para uma pasta de trabalho fora do repositório). A Fase 2 termina com o relatório completo e a linha exata `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`, e o turno acaba ali. A Fase 3 só começa com uma resposta afirmativa.

**Executar, e não só ler.** A análise manual mostrou que vários problemas só aparecem rodando (o pedido gravado pela metade, o crash do Node, a task que vence hoje já nascer atrasada). Por isso o `verify.py` sobe a aplicação numa cópia, numa porta livre, e roda uma lista de cenários HTTP. Existem dois tipos:

- `contract`: como o endpoint responde hoje. É gravado antes e comparado depois, para separar regressão de mudança intencional.
- `fix`: reproduz um achado CRITICAL ou HIGH. Antes da refatoração tem que reproduzir (se não reproduz, ou o cenário está errado ou o achado não existe, e ele não entra no relatório); depois tem que passar.

Na Fase 3, o `verify.py after` termina com código 0 ou 2. Se falha, o modelo corrige o **código** e roda de novo, até 3 vezes. Cada mudança de comportamento proposital precisa de uma entrada `changes` com o achado como motivo. O `✓` do bloco final só pode aparecer para o que foi verificado.

**Regras que a skill se impõe** (estão no `SKILL.md`): nenhuma afirmação sem fonte (achado tem arquivo e linha; "funciona" tem execução), valores de segredo nunca aparecem em relatório ou mensagem, todo CRITICAL e HIGH é corrigido mesmo quando muda o contrato da API (e a mudança é declarada), a aplicação tem que subir **sem nenhuma variável de ambiente**, e a skill não faz commit nem push.

## Anti-patterns do catálogo e por quê

O catálogo tem 31 entradas em quatro famílias. Cada uma traz severidade, o sinal de detecção concreto ("query SQL concatenada com `+`", e não "código ruim"), e o que *não* conta como o problema, para reduzir falso positivo.

| Família | IDs | O que cobre |
|---|---|---|
| Segurança | SEC-01 a SEC-11 | SQL injection, rota que executa comando do cliente, segredo no código ou na resposta, senha em texto puro ou com hash fraco, credencial na resposta, rota sensível sem autenticação, autenticação de fachada, escalada de privilégio por atribuição em massa, dado sensível em log, debug ligado e CORS aberto |
| Arquitetura | ARC-01 a ARC-06 | God class, regra de negócio na camada errada, estado global mutável, efeito externo acoplado ao handler, ausência de error handler central, callbacks aninhados |
| Dados | DAT-01 a DAT-07 | Escritas sem transação, invariante de negócio não garantida, integridade referencial, N+1, status sem máquina de estados, entrada sem validação de tipo, agregação que conta o que não deveria |
| Qualidade | QLT-01 a QLT-07 | Entrada que derruba o processo, erro engolido ou vazado, lógica duplicada, código morto, nomes e magic numbers, `print` como log, API deprecated |

A escolha veio da análise manual: as 48 ocorrências que achei à mão caem todas nessas famílias, e a maioria se repete entre Python e Node. Duas entradas vêm direto da análise manual e do que ela mostrou só rodando: **QLT-01** (exceção dentro de callback assíncrono mata o processo) e **SEC-09** (cartão e chave de gateway no log). A **DAT-07** (o relatório de faturamento somava pedidos cancelados) entrou depois, quando a execução de teste da skill revelou o problema. A tabela de APIs deprecated (`datetime.utcnow`, `Model.query.get`, entre outras) fica no próprio catálogo, em QLT-07, com a versão em que cada uma foi deprecada e a substituta.

## Como garanti que é agnóstica de tecnologia

1. **O catálogo descreve o problema, não a linguagem.** Cada entrada tem o sinal em termos gerais e, quando a sintaxe muda, exemplos nas duas stacks. Os mesmos IDs apareceram em Python e em Node.
2. **O que muda por stack está isolado em `references/stacks/`.** `flask.md` e `express.md` dizem como subir a aplicação, onde fica a conexão com o banco, como registrar error handler e blueprints/rotas. `other.md` é o guia para uma stack que a skill não conhece: descobrir o comando de start pelo manifesto, mapear o equivalente de cada camada e aplicar o mesmo catálogo.
3. **A estrutura alvo é descrita por responsabilidade.** `mvc-architecture.md` fala em config, models, controllers, rotas/views, serviços, middlewares e entry point, e deixa o nome do arquivo para a convenção da linguagem (`produto_model.py` em Python, `user.model.js` em Node).
4. **Os scripts usam só a biblioteca padrão do Python** e rodam em Windows, macOS e Linux. O `verify.py` não conhece Flask nem Express: ele recebe o comando de start e as variáveis no `scenarios.json` e fala HTTP.
5. **A skill adapta a Fase 3 ao grau de organização.** O `project-analysis.md` classifica o projeto (monolito, parcialmente organizado, já em camadas) olhando onde a regra de negócio está, e não o nome das pastas. O projeto 3 manteve `models/` e `routes/` e ganhou o que faltava; os projetos 1 e 2 foram reconstruídos.

**Limite honesto:** só foi exercitada em Flask e Express. O `other.md` e a promessa de agnosticismo para Django, Spring, Rails, Go etc. não foram testados.

## Desafios encontrados e como resolvi

- **O modelo gerava o relatório e seguia direto para a Fase 3.** A pausa tinha que ser garantida: o `SKILL.md` manda terminar o turno depois da linha `[y/n]`, e a execução só continua com uma nova chamada (`--resume`) carregando a resposta. Testei a pausa nos três projetos: o código ficou intocado até o `y`.
- **O relatório resumia em vez de mostrar.** Em execuções não interativas o modelo devolvia uma lista curta de achados. Passei a exigir a cópia integral do `audit-report.md` na mensagem final, com todos os achados.
- **A aplicação refatorada exigia variáveis de ambiente.** Nos primeiros testes ela se recusava a subir sem `SECRET_KEY`, o que quebra o "aplicação inicia sem erros". A regra agora é: sem variável nenhuma tem que subir (usando segredo aleatório com aviso no log), e o `scenarios.json` fixa `env.after` vazio.
- **Correções que abriam outro buraco.** Em uma execução a skill exigiu login, mas deixou criar pedido anônimo e deixou o relatório público. O `risk-tests.md` ganhou cenários de "o caminho alternativo também está fechado?", e no projeto 2 a skill acabou pegando sozinha que o checkout permitia matricular-se numa conta existente sem senha.
- **`verify.py` em segundo plano.** No projeto 3 o modelo mandou o `verify.py` para background e encerrou o turno sem relatório. Acrescentei a regra de rodar em primeiro plano, com timeout de 10 minutos, e nunca encerrar o turno com ele rodando.
- **Windows.** Caminhos com `\`, `python` x `python3`, processos filhos que sobrevivem ao pai e venvs dentro do projeto exigiram scripts próprios que criam o ambiente fora do repositório, escolhem porta livre e encerram a árvore de processos.
- **Variação entre execuções.** O número de achados muda de uma execução para outra (o modelo às vezes junta ou separa achados parecidos). A mitigação foi tornar o catálogo mais específico e exigir verificação executável para CRITICAL e HIGH. Os relatórios entregues são os da execução final da skill; a análise manual continua sendo a referência independente.
- **Efeito comprovado por consulta ao banco.** Alguns problemas (hash que migra no login, órfãos após DELETE) não aparecem na resposta HTTP. Os cenários aceitam uma verificação por SQL na cópia do banco.
- **Consistência.** Rodei a primeira versão da skill (em português) nos projetos para testá-la, depois a traduzi e a refinei. Para as três entregas valerem como produto da mesma skill, refiz os projetos 1 e 2 a partir do código original com a versão final, e confirmei que as três cópias são idênticas.

---

# Resultados

## Resumo dos relatórios

Relatórios completos em [`reports/`](reports/).

| Projeto | Stack | Arquivos analisados | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|
| 1. [`code-smells-project`](reports/audit-project-1.md) | Python + Flask 3.1.1, SQLite | 4 | 7 | 8 | 6 | 5 | **26** |
| 2. [`ecommerce-api-legacy`](reports/audit-project-2.md) | Node.js + Express 4.18, SQLite em memória | 3 | 6 | 6 | 5 | 3 | **20** |
| 3. [`task-manager-api`](reports/audit-project-3.md) | Python + Flask 3.0 + SQLAlchemy | 15 | 5 | 4 | 7 | 4 | **20** |

Comparação com a análise manual (17, 15 e 16 achados): a skill achou mais nos três e confirmou o que eu tinha achado. Os achados extras vieram de varrer o código inteiro com o catálogo e de sondar a aplicação rodando (por exemplo, o checkout em conta alheia sem senha no projeto 2 e o `Model.query.get`/`utcnow` contados um a um no projeto 3).

## Antes e depois da estrutura

**Projeto 1: `code-smells-project`**: monólito, 4 arquivos, ~780 linhas → MVC, ~940 linhas.

```
ANTES                         DEPOIS
app.py                        app.py                    (entry point fino)
controllers.py                .env.example
models.py                     src/
database.py                   ├── app.py                (create_app)
                              ├── database.py
                              ├── config/{settings,constants}.py
                              ├── models/{produto,usuario,pedido}_model.py
                              ├── controllers/{produto,usuario,pedido,relatorio,admin,health}_controller.py + validators.py
                              ├── views/{produto,usuario,pedido,sistema}_routes.py
                              ├── services/{relatorio,notificacao}_service.py
                              └── middlewares/{auth,error_handler}.py
```

**Projeto 2: `ecommerce-api-legacy`**: 3 arquivos, ~180 linhas, uma God Class → MVC, ~510 linhas.

```
ANTES                         DEPOIS
src/app.js                    src/
src/AppManager.js (god class) ├── app.js                (entry point)  └── createApp.js
src/utils.js                  ├── config/{index,logger}.js
                              ├── database/{connection,schema}.js
                              ├── models/{user,course,enrollment,payment,audit-log}.model.js
                              ├── controllers/{auth,checkout,report,user}.controller.js
                              ├── routes/index.js
                              ├── services/{password,token,payment}.service.js
                              └── middlewares/{auth,errors}.js
```

**Projeto 3: `task-manager-api`**: já tinha pastas, mas sem controllers e com regra de negócio nas rotas → camada de controllers e infraestrutura que faltavam, ~1.160 → ~1.220 linhas.

```
ANTES                         DEPOIS
app.py                        app.py                    (create_app + entry point)
models/                       config/settings.py
routes/ (regra de negócio)    database.py
services/                     models/                   (mantido)
utils/helpers.py              routes/                   (agora só HTTP; + request_helpers.py)
seed.py                       controllers/{auth,user,task,category,report}_controller.py
                              services/notification_service.py
                              middlewares/{auth,error_handler}.py
                              utils/{clock,constants,errors,tokens,validators}.py
                              seed.py, .env.example, README.md   (helpers.py removido)
```

## Checklist de validação

Legenda: ✅ atendido e conferido; ➖ não se aplica.

### Projeto 1: `code-smells-project`

- **Fase 1**: ✅ Linguagem detectada (Python) · ✅ Framework detectado (Flask 3.1.1) · ✅ Domínio descrito (e-commerce: produtos, usuários, pedidos) · ✅ Número de arquivos (4) condiz com a realidade
- **Fase 2**: ✅ Segue o template · ✅ Todo achado com arquivo e linhas · ✅ Ordenado CRITICAL → LOW · ✅ Mínimo de 5 achados (26) · ➖ APIs deprecated: o relatório registra que não há · ✅ A skill pausou e pediu confirmação
- **Fase 3**: ✅ Estrutura MVC · ✅ Configuração extraída (`config/settings.py`, sem segredo hardcoded) · ✅ Models criados · ✅ Views/rotas separadas · ✅ Controllers concentram o fluxo · ✅ Error handler centralizado (`middlewares/error_handler.py`) · ✅ Entry point claro (`app.py`) · ✅ Sobe sem erros · ✅ Endpoints originais respondem (13/13 cenários de contrato; 24/24 cenários de correção)

### Projeto 2: `ecommerce-api-legacy`

- **Fase 1**: ✅ Linguagem (JavaScript/Node.js) · ✅ Framework (Express 4.18) · ✅ Domínio (LMS com checkout: cursos, matrículas, pagamentos) · ✅ Número de arquivos (3)
- **Fase 2**: ✅ Template · ✅ Arquivo e linhas · ✅ Ordenado · ✅ Mínimo 5 (20) · ➖ APIs deprecated: nenhuma no código (os avisos do `npm install` são de dependências transitivas do `sqlite3`) · ✅ Pausou e pediu confirmação
- **Fase 3**: ✅ MVC · ✅ Configuração extraída (`config/index.js`; chave do gateway e senha do banco saíram do código) · ✅ Models · ✅ Rotas separadas · ✅ Controllers · ✅ Error handling central (`middlewares/errors.js`) · ✅ Entry point (`src/app.js` + `createApp.js`) · ✅ Sobe sem erros · ✅ Endpoints originais respondem (7/7 contrato; 7/7 correção)

### Projeto 3: `task-manager-api`

- **Fase 1**: ✅ Linguagem (Python) · ✅ Framework (Flask 3.0 + Flask-SQLAlchemy 3.1.1) · ✅ Domínio (gerenciador de tarefas: usuários, tarefas, categorias, relatórios) · ✅ Número de arquivos (15)
- **Fase 2**: ✅ Template · ✅ Arquivo e linhas · ✅ Ordenado · ✅ Mínimo 5 (20) · ✅ APIs deprecated detectadas (`Model.query.get` ×16, `datetime.utcnow` ×22) · ✅ Pausou e pediu confirmação
- **Fase 3**: ✅ MVC (models e routes mantidos, controllers criados) · ✅ Configuração extraída (`config/settings.py`) · ✅ Models · ✅ Routes separadas · ✅ Controllers · ✅ Error handler central · ✅ Entry point (`app.py` com `create_app`) · ✅ Sobe sem erros · ✅ Endpoints originais respondem (24/24 contrato; 12/12 correções reproduzidas passam)

## Aplicações rodando após a refatoração

Logs do servidor e das requisições, capturados das cópias refatoradas do repositório, ficam em [`docs/evidencias/`](docs/evidencias/): [projeto 1](docs/evidencias/projeto-1-execucao.md), [projeto 2](docs/evidencias/projeto-2-execucao.md) e [projeto 3](docs/evidencias/projeto-3-execucao.md). Nenhuma variável de ambiente foi definida em nenhum deles. Trechos:

```text
# Projeto 1: python app.py
SECRET_KEY is not set: using a random key, issued tokens stop working on restart
 * Running on http://127.0.0.1:5000
$ POST /login com injeção SQL        -> HTTP 401   (antes: 200, logado como admin)
$ POST /admin/query (anônimo)        -> HTTP 404   (rota removida)
$ GET /usuarios (anônimo)            -> HTTP 401   (antes: 200 com todas as senhas)

# Projeto 2: npm start
[WARN] AUTH_SECRET não definido: usando um segredo aleatório (...)
[INFO] Frankenstein LMS rodando na porta 3000...
$ GET /api/admin/financial-report (anônimo)  -> HTTP 401
$ POST /api/checkout com card numérico       -> HTTP 400  (antes: o processo morria), servidor segue de pé

# Projeto 3: python seed.py && python app.py
 * Running on http://127.0.0.1:5000
$ GET /tasks (anônimo)                       -> HTTP 401
$ POST /users com role=admin (anônimo)       -> HTTP 201, "role":"user"  (antes: criava admin)
$ GET /reports/summary (admin)               -> HTTP 200
```

Além dos cenários da própria skill, repeti a verificação por fora, direto das pastas entregues: injeção SQL no login, `/admin/query`, `reset-db` anônimo, pedido com estoque insuficiente, cancelamento devolvendo estoque (projeto 1); cartão numérico que antes derrubava o servidor, exclusão sem órfãos, cartão e chave fora do log (projeto 2); conta MD5 antiga ainda entrando e o hash sendo atualizado, token falso recusado, cadastro com `role: admin` virando `user`, task que vence hoje não atrasada (projeto 3).

## Observações sobre o comportamento em stacks diferentes

- **A mesma skill, o mesmo catálogo, resultados coerentes.** Os achados de segurança (segredo no código, hash fraco, rota sem autenticação, N+1, falta de transação) apareceram em Flask e em Express com os mesmos IDs.
- **Só a Fase 3 muda de forma.** Em Flask a skill usa `create_app`, blueprints e `before_request`/`errorhandler`. Em Express usa `createApp`, `Router`, middlewares de autenticação e de erro. No Express o cuidado extra foi com a exceção lançada dentro do callback do SQLite (a causa do crash): o cenário de cartão numérico confirma que agora vira 400 e o servidor segue de pé.
- **Projeto parcialmente organizado exige menos e mais ao mesmo tempo.** No projeto 3 a skill preservou o que já estava certo (`models/`, `routes/`) e se concentrou em tirar a regra de negócio das rotas. Foi também o único em que teve de manter compatibilidade com dados já existentes (contas com MD5).
- **Mudar contrato é inevitável.** Em todos os projetos corrigir CRITICAL exigiu mudar comportamento (autenticação obrigatória, 400 no lugar de 500, rota removida). A skill lista cada mudança em "Behavior changes" com o achado que a motivou.
- **Histórico do Git.** A chave `pk_live_` do projeto 2 saiu do código, mas continua no histórico do Git do repositório original. A skill avisa para rotacioná-la; reescrever o histórico não é papel dela.
- **Ao rodar de novo, o resultado muda um pouco.** Número de achados e nomes de arquivos novos variam; os achados CRITICAL e as propriedades verificadas (boot sem variável, contrato, correções) se mantiveram.

---

# Como Executar

## Pré-requisitos

- **Claude Code** instalado e autenticado (`claude --version` responde, e `claude` abre a sessão sem pedir login).
- **Python 3.10+** no PATH (os scripts da skill e os projetos 1 e 3). Testado com 3.13.
- **Node.js 18+** e npm (projeto 2). Testado com Node 23.
- **Git**. A skill checa `git status` antes de refatorar e nunca faz commit.
- Acesso à internet para instalar as dependências dos projetos (`pip`, `npm`).

## Executar a skill em cada projeto

A skill já está dentro de cada projeto, em `.claude/skills/refactor-arch/`. O Claude Code a carrega quando é aberto na pasta do projeto.

```bash
# Projeto 1
cd code-smells-project
claude
# dentro do Claude Code:
/refactor-arch
```

```bash
# Projeto 2
cd ecommerce-api-legacy
claude
/refactor-arch
```

```bash
# Projeto 3
cd task-manager-api
claude
/refactor-arch
```

Fluxo em cada um: a skill roda as Fases 1 e 2 e termina com o relatório e a pergunta `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`. Responder `y` inicia a refatoração; `n` encerra sem tocar no código.

**Importante:** as pastas dos projetos deste repositório já estão refatoradas. Para repetir o experimento, extraia o código original do commit inicial do fork (`git archive <commit-inicial> <projeto>` ou `git checkout <commit-inicial> -- <projeto>` numa cópia) e rode a skill nessa cópia. Os relatórios em `reports/` foram gerados assim.

Modo não interativo (como foram geradas as execuções deste trabalho; mesmo `y` pelo `--resume`):

```bash
claude -p "/refactor-arch" --output-format json --permission-mode acceptEdits \
  --allowedTools "Read,Grep,Glob,Write,Edit,Bash(python:*),Bash(git status:*),Bash(mkdir:*)"
# o JSON traz o session_id; depois de ler o relatório:
claude -p "y" --resume <session_id> --permission-mode acceptEdits \
  --allowedTools "Read,Grep,Glob,Write,Edit,Bash(python:*),Bash(git status:*),Bash(mkdir:*)"
```

## Rodar as aplicações refatoradas

| Projeto | Comandos | Porta |
|---|---|---|
| 1. `code-smells-project` | `pip install -r requirements.txt` · `python app.py` | 5000 |
| 2. `ecommerce-api-legacy` | `npm install` · `npm start` | 3000 |
| 3. `task-manager-api` | `pip install -r requirements.txt` · `python seed.py` · `python app.py` | 5000 |

Nenhuma variável é obrigatória (cada projeto tem um `.env.example` com as opcionais, e o README de cada pasta explica a autenticação). Sem `SECRET_KEY`/`AUTH_SECRET` os tokens usam um segredo aleatório e deixam de valer a cada reinício. Contas de seed: `admin@loja.com` (projeto 1), `leonan@fullcycle.com.br` (projeto 2) e `joao@email.com` (projeto 3, admin). As senhas estão no README de cada projeto (no projeto 1, no seed em `src/database.py`).

## Como validar que a refatoração funcionou

1. **A aplicação sobe sem configurar nada** (comandos da tabela acima).
2. **Os endpoints originais respondem.** Exemplos prontos:
   ```bash
   # projeto 1
   curl localhost:5000/health
   curl localhost:5000/produtos
   # projeto 2: o login devolve o token usado no relatório
   curl -X POST localhost:3000/api/auth/login -H "Content-Type: application/json" -d '{"email":"leonan@fullcycle.com.br","password":"123"}'
   # projeto 3: sem token deve dar 401
   curl localhost:5000/tasks
   ```
3. **Os problemas CRITICAL não reproduzem.** Projeto 1: `POST /login` com `admin@loja.com' --` deve dar 401 e `POST /admin/query` deve dar 404. Projeto 2: `GET /api/admin/financial-report` sem token deve dar 401. Projeto 3: `POST /users` com `"role":"admin"` deve criar um usuário com `role: user`.
4. **Confira o relatório** da skill (`reports/audit-project-N.md`) e o bloco `PHASE 3: REFACTORING COMPLETE`: o `✓` só aparece para o que o `verify.py` conferiu, e qualquer `✗` ou `⚠` vem com o motivo.
5. **Estrutura:** `find`/`tree` no projeto deve mostrar `config/`, `models/`, `controllers/`, rotas/views e `middlewares/`, com o entry point só montando a aplicação.
