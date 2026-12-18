# Other stacks

Use this when the project is neither Flask nor Express. The rules in `mvc-architecture.md` apply
unchanged; what changes is the mapping to the framework's idiom.

1. Find out the framework's convention and follow it. Django already has `models.py` and `views.py`;
   Spring has `@RestController`, `@Service`, `@Repository`; Rails has `app/models` and
   `app/controllers`. Do not impose the Flask or Express tree.
2. Locate the native equivalent of: environment configuration, router, error middleware,
   transaction, password hashing. Prefer what the framework already ships over a new dependency.
3. For the scenarios, find the command that starts the application and how to pass the port.
   `verify.py env` only installs Python and Node dependencies: on other stacks, use the project's
   package manager in a copy outside of it.
4. If the application cannot be started on this machine, tell the user before Phase 3. Without a run
   there is no proof that nothing broke, and whether to proceed is their decision.
