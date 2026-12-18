# Aetherion Dynamics (web)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}`
**Target:** `http://34.14.161.157:8083`

### What I saw
A static marketing site served by Werkzeug (Flask). The description: employee badge on the internal API, manager-only secret, API shipped in a hurry, developers didn't clean up after themselves. Probing paths found `/graphql` responding (GET error "Must provide query string", POST with `{__typename}` → `Query`).

### Tools used
- Python `urllib` GraphQL client (`gql_introspect.py`, `gql_probe.py`, `gql_exploit.py`), curl for path probing.
- Session cookie (Flask signed cookie) is returned in `Set-Cookie`; the scripts pass it back via `Cookie`.

### The cycle
1. Ran a standard GraphQL introspection query on `/graphql`. Schema:

   - Query: `me`, `companySecret`, `debugSqlQuery(query)`, `internalLogViewer(date, file)`, `adminPanelConfig(token)`, `serverTime`, `listActiveSessions(filter)`, `systemVersion`
   - Mutation: `updateMetadata(metadataJson)`, `promoteToManager`, `resetPassword(email)`, `uploadAvatar(filename, imageData)`, `legacyLogin(password, username)`
2. `me` → `User: guest_employee | Role: EMPLOYEE | Metadata: {"theme":"light","notifications":true}`.
3. `companySecret` → "Access Denied: Managers Only." `promoteToManager` → "Unauthorized: You must be a Manager or in Debug Mode."
4. Tried `updateMetadata(metadataJson: "{\"role\":\"MANAGER\"}")` → the server validated the keys:

   ```
   Invalid Config Key: 'role'. Allowed keys are: ['theme', 'notifications', 'debug_mode']
   ```

   That `debug_mode` key is the leftover developer setting.
5. Sent `updateMetadata(metadataJson: "{\"debug_mode\": true}")`, kept the reissued session cookie, then called `promoteToManager` → `newRole: "MANAGER"`.
6. Queried `companySecret` with the manager session → flag.

### Dead ends / pivots
- The SQL debug query was disabled by policy; the log viewer had no interesting files. The metadata-key error message was what pointed to `debug_mode`.

### Result
```
updateMetadata({"debug_mode": true}) -> ok
promoteToManager                     -> newRole: MANAGER
companySecret                        -> Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}
```

### Ferdin varun B — my run
I found `/graphql` by probing, introspected the schema, and saw `updateMetadata` / `promoteToManager`. The `promoteToManager` error mentioned "Debug Mode", the metadata key validation then showed `debug_mode` is allowed, so I set it, promoted to manager, and read `companySecret`.

### Thilak C — my run
I re-ran the three-step exploit from a clean session, checking the cookie was carried between requests, and confirmed the same flag.
