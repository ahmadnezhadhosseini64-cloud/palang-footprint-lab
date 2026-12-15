# Sanitized Host-2 / Repository 5 proposal

Status: PROPOSED / NOT CREATED / NOT ADMITTED.

LAB already owns the public synthetic model, stable event revision contract, daily model tests and hosted-runner diagnostics. A fifth public repository is justified only if it has a distinct Host-2 bootstrap role that LAB cannot satisfy; duplicating the same tests is not an architectural improvement.

If the future role is synthetic-only, a public repository can use standard GitHub-hosted runners without compute-minute charges, but Actions system limits remain. A private repository does not create an additional independent compute allowance; usage is tied to the owner's billing account. A public repository must not contain owner data, secrets, private ledger rows or private receipt bodies.

A fifth repository, if later approved, receives only sanitized read-only Mother pointer metadata. It receives no Mother/RAHM write credentials, raw owner IN/OUT or private canonical ledger. It cannot create a new queue, task, scheduler or production authority.

No repository by itself creates a persistent service, runner machine, external host or network path. Host-2 identity, operation, visibility, runner type, least-privilege permission, network/delivery boundary and proof criteria must be established before creation. Owner authorization is required.
