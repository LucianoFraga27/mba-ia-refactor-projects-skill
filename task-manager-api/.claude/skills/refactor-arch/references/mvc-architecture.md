# Target architecture: MVC (Phase 3)

In an API there is no HTML to render: the **View** is the routing layer, which receives the request
and returns the response.

## Responsibility of each layer

| Layer | Does | Does not | Question to tell if it is in the right place |
|---|---|---|---|
| **Config** | Reads port, database, secrets, CORS origins and flags from the environment | Hold a literal secret | "Can this run in another environment without editing code?" |
| **Models** | Persistence and entity rules: parameterized queries or ORM, invariants, state transitions, serialization without sensitive fields | Know about HTTP, `request`, status codes | "Could I use this in a script, without a web server?" |
| **Controllers** | Orchestrates the use case: validates input, calls models and services, delimits the transaction, raises application errors | Write SQL, define routes | "Can I read this and understand the whole use case?" |
| **Views / Routes** | Binds method + path to a controller, extracts request data, applies authentication, builds status and body | Compute, decide rules, access the database | "If I swap the web framework, is this the only folder that changes?" |
| **Services** | External integrations: e-mail, payment, notification | Domain rules | "Could I swap this for a fake in a test?" |
| **Middlewares** | Central error handling, authentication | Business logic | "Does this apply to several routes?" |
| **Entry point** | Creates the app, loads config, registers routes and middlewares, starts the server | Anything else | "Does it fit on one screen?" |

Dependencies point inward: `routes → controllers → models → database`. A layer never imports the
one above it.

## How much to change, by the Phase 1 level

- **Monolithic:** create the full structure and move the code by domain. Delete the old files once
  their content has migrated; do not leave two versions of the same code.
- **Partially organized:** reuse the folders that exist, create only the missing ones and move the
  logic from the routes into controllers and models. Code that is ready but unused (a helper, a
  domain method) either starts being used or is deleted.
- **Layered:** fix the findings in place. No reorganization.

One file per entity in models; one per resource in controllers and in routes. Follow the naming
convention and the language the project already uses.

## What is preserved

- Method and path of every route, query parameters.
- Names of input and output fields, even the ugly ones. Renaming breaks the client.
- Response envelope and happy-path status codes.
- The command the project README says to run and the default port (which starts accepting `PORT`).
  That command must work on a clean machine, **without setting any environment variable**: every
  new variable has a safe default. For a secret, the default is a random value generated at boot,
  with a warning in the log. Never make the application refuse to start over a missing variable.
- Seed data.

## What may change

Only what a finding requires, and each change is declared to the user:

- Invalid input starts answering 400, 404 or 409.
- A sensitive field leaves the response.
- An endpoint that executes arbitrary commands stops existing.
- A SEC-06 route starts requiring a credential.
- Errors come out as JSON, without internal detail.

A CRITICAL or HIGH finding is fixed even if the fix changes the contract. A contract improvement
with no serious finding behind it (pagination, renaming a field) is out of scope.
