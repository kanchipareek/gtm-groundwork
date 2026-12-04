# connections

what this workspace talks to, and what it costs.

| what | how | cost |
|---|---|---|
| deepline | cli, `deepline tools execute <tool_id> --input '<json>' --json` | credits per lookup. `deepline describe <tool_id> --json` shows the price. every call is logged to memory/deepline-log.csv by a hook |
| dns checks | python stdlib + dnspython or `dig` if installed, else google dns-over-https | free |
| sender | your own sender reads outputs/send-ready.csv | whatever your inboxes cost |
| crm | csv exports into data/ (closed-won, closed-lost, customers, open-deals) | free |

no MCP servers are required. if you add one (a crm, a call recorder), add it to `.mcp.json` and give it only the access the job needs.
