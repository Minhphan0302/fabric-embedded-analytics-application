# Enterprise integration reference

The public portal is a static client-side simulation. It contains no production credentials, tokens, or live endpoints.

Enterprise hosting reference: Microsoft Fabric Apps provides managed application hosting; Rayfin SDK and CLI support application development and deployment. Rayfin backend functions form the trusted integration boundary.

Production implementation: validate Entra ID identity on the server, check application and report permissions for every request, obtain service principal credentials from a secret store, call Power BI REST APIs to generate scoped embed tokens, and renew only after reauthorization. Never expose service principal secrets to the browser.

Synchronization: authorize administrators on the server, acquire a durable environment-scoped lock, capture a permission snapshot, submit a Fabric pipeline job and persist its run ID, poll status, compare the final snapshot, invalidate permission caches and record diagnostics. A monitoring timeout is not proof that a pipeline stopped: retain a review state and reconcile the external run before allowing another execution. Use transactional persistence and sanitized correlation IDs.

The demo uses an in-memory lock and read-only snapshots. It does not alter permissions, and simulated runs disappear on reload. Historical records are independent synthetic examples. No backend adapter is deployed.
