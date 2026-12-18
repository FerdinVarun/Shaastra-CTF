# 404 (web)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}`
**Target:** `http://34.14.161.157:8082`

### What I saw
A 404 page with a "Report this broken link" form. The inline JS posts `{message}` to `/api/report` with an `X-Team-Token` header ("from your rCTF profile") and an `X-Vault` header read from `localStorage.nf_vault`. A comment says "tickets are filed as JSON", and `/static/triage.js` is a staff vault UI.

### Tools used
- `curl` and Python `urllib` for the API calls; source inspection of `/static/triage.js`.
- The team token was the "Team Invite" URL token found on the rCTF profile page.

### The cycle
1. Found the accepted `X-Team-Token`: the rCTF profile → Team Invite → Reveal gives `http://34.14.161.157/login?token=...`; the token from that URL is what `/api/report` accepts (it rejected the plain login token with `invalid_team_token`).
2. `POST /api/report` with `{"message":"hello"}` returned the raw ticket the server built by concatenating our message into JSON:

   ```
   {"reporter":"Cyber Knights","visibility":"public","note":"hello"}
   ```

3. **JSON injection / duplicate key:** sent

   ```json
   {"message":"x\", \"visibility\":\"internal"}
   ```

   The raw string became `{"reporter":"Cyber Knights","visibility":"public","note":"x", "visibility":"internal"}`. The parser keeps the later duplicate key, so the ticket is treated as internal → response becomes `"status":"escalated"` and includes `"staff": {"app":"/static/triage.js","vault":"<vault-token>"}`.
4. Used that as `X-Vault` on `/api/vault/me` and `/api/vault/snapshot`. Rules: `self_ruin_allowed: true`, `min_ruins: 2`, `max_ruins: 4`.
5. `POST /api/vault/ruin {"target":"<our team id>"}` → `"result":"self_ruined"` and the response contains `"flag":"Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}"`. No other teams were ruined.

### Dead ends / pivots
- The `X-Vault` endpoints return `403 no_vault_access` without the token; the token only appears in the escalated report response, so the JSON injection was the key step.
- The team token from localStorage (the rCTF login token) was rejected; the invite token was the right one.

### Result
```
POST /api/vault/ruin {"target":"<own team id>"}
-> {"ok":true,"result":"self_ruined","flag":"Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}", ...}
```

### Ferdin varun B — my run
The report form told me tickets are filed as JSON and the message is pasted into the JSON string. I injected `", "visibility":"internal` into the message so the duplicate key flips visibility, which returned a staff vault token. With `X-Vault`, I called `ruin` on our own team to get the flag.

### Thilak C — my run
I read `/static/triage.js` to learn the vault rules and endpoints, tested the injection payloads over curl, and verified the escalated response and the self-ruin flag independently.
