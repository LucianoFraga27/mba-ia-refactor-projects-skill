# Project analysis (Phase 1)

`map_project.py` delivers the facts. This file says how to turn the facts into a diagnosis. Every
conclusion needs a source: a manifest, a file or a line.

## Language, framework and version

| Evidence | Conclusion |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile` | Python. Framework from the dependency: `flask`, `django`, `fastapi` |
| `package.json` | Node.js (TypeScript if there are `.ts` files). Framework: `express`, `fastify`, `koa`, `@nestjs/core` |
| `go.mod`, `pom.xml`/`build.gradle`, `Gemfile`, `composer.json` | Go, Java/Kotlin, Ruby, PHP |
| No manifest | Language with the most lines in `lines_by_language`; framework from the imports |

Confirm the framework in the code (`Flask(__name__)`, `express()`). For the version, prefer the
lockfile; without one, quote the version or range declared in the manifest.

## Database

Identify three things:

1. **Which:** driver or ORM (`sqlite3`, `flask-sqlalchemy`, `pg`, `mongoose`...).
2. **Where it lives:** file on disk, memory (`:memory:`) or external server. This changes what can
   be verified later: a file database accepts checks by SQL; an in-memory one only by HTTP.
3. **How it is created:** at boot, by a seed script, or it already exists. If it depends on a seed,
   the seed goes into the scenarios' `setup`.

## Current architecture

Do not classify by folder names. Open the largest files and answer: **where is the business logic?
where is the database access? where is the HTTP?** The answer sets the level:

| Level | Situation | What Phase 3 will do |
|---|---|---|
| **Monolithic** | HTTP, logic and data mixed in the same files or the same class | Create the layers and redistribute the code by domain |
| **Partially organized** | Layer folders exist, but there is business logic or SQL in the handlers, or a whole layer is missing | Keep what plays its role, create what is missing, move the logic to the right place |
| **Layered** | Each layer does its own job | Targeted fixes only; do not reorganize for its own sake |

Write the architecture in one sentence with numbers and names: "Monolithic: 4 files, 780 lines;
`models.py` holds the SQL and logic of 4 domains; no service layer".

## Domain

Infer it from the tables, routes and entities, and say in one line what the system does and with
which entities. The project README is for confirming, not for replacing the code.

## Counting endpoints

The map's `routes` field lists paths found by text pattern. Check the methods of each one in the
code: the same path with GET and POST is two endpoints, and router or blueprint prefixes change the
final path.
