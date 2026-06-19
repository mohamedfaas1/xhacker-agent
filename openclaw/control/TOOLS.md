# Sara OpenClaw Tools

Every Sara tool must validate input, enforce permissions, record an audit event, return structured JSON, avoid raw shell execution, and treat channel input as untrusted.

## sara.system_status

- Purpose: Return basic Sara/OpenClaw runtime status.
- Input schema: `{"include_metrics": boolean}`
- Output schema: `{"ok": boolean, "tool": string, "status": object, "audit_id": string}`
- Permission level: low.
- Safe examples: `{"include_metrics": true}`
- Denied examples: `{"command": "ps aux"}`
- Audit log behavior: record caller, channel, session, tool, decision, and timestamp.
- Timeout behavior: 5 seconds.

## sara.safe_file_read

- Purpose: Read a scoped project file.
- Input schema: `{"path": string, "max_bytes": integer}`
- Output schema: `{"ok": boolean, "tool": string, "path": string, "content": string, "truncated": boolean, "audit_id": string}`
- Permission level: medium.
- Safe examples: `{"path": "README.md", "max_bytes": 20000}`
- Denied examples: `{"path": "/etc/shadow", "max_bytes": 50000}`
- Audit log behavior: record path, byte limit, approval status, and denial reason when blocked.
- Timeout behavior: 5 seconds.

## sara.report_generate

- Purpose: Generate Markdown reports from provided findings.
- Input schema: `{"title": string, "sections": array}`
- Output schema: `{"ok": boolean, "tool": string, "markdown": string, "audit_id": string}`
- Permission level: low.
- Safe examples: `{"title": "Security Summary", "sections": [{"heading": "Findings", "body": "Auth fixed."}]}`
- Denied examples: `{"title": "", "sections": "raw"}`
- Audit log behavior: record title and section count.
- Timeout behavior: 10 seconds.

## sara.threat_intel_lookup

- Purpose: Enrich indicators using configured defensive threat-intel APIs.
- Input schema: `{"indicator": string, "indicator_type": string}`
- Output schema: `{"ok": boolean, "tool": string, "indicator": string, "sources": object, "audit_id": string}`
- Permission level: medium.
- Safe examples: `{"indicator": "example.com", "indicator_type": "domain"}`
- Denied examples: `{"indicator": "internal.local", "indicator_type": "domain"}`
- Audit log behavior: record indicator hash, selected sources, approval status, and channel.
- Timeout behavior: 20 seconds.

## sara.osint_passive_lookup

- Purpose: Run passive, defensive OSINT for a public domain.
- Input schema: `{"domain": string}`
- Output schema: `{"ok": boolean, "tool": string, "domain": string, "summary": string, "data": object, "audit_id": string}`
- Permission level: medium.
- Safe examples: `{"domain": "example.com"}`
- Denied examples: `{"domain": "localhost"}`
- Audit log behavior: record normalized domain, approval status, and source channel.
- Timeout behavior: 30 seconds.

## sara.n8n_workflow_trigger

- Purpose: Receive signed n8n workflow requests and map them to approved Sara tools.
- Input schema: `{"action": string, "data": object}`
- Output schema: `{"ok": boolean, "tool": string, "action": string, "result": object, "audit_id": string}`
- Permission level: high.
- Safe examples: `{"action": "status", "data": {}}`
- Denied examples: `{"action": "command", "data": {"command": "whoami"}}`
- Audit log behavior: record webhook action, signature validation result, caller, and denial reason when blocked.
- Timeout behavior: 30 seconds.

## sara.imported_archives

- Purpose: Summarize, search, inspect, and admin-review archive manifest metadata without executing imported code.
- Input schema: `{"action": "summary|list|skipped|failed|search|quarantine|detail|review_candidates|mark_reviewed|mark_rejected|promotion_plan", "query": string, "id": integer, "status": string, "archive_type": string, "limit": integer}`
- Output schema: `{"ok": boolean, "tool": string, "summary": object, "archives": array, "audit_id": string}`
- Permission level: low.
- Safe examples: `{"action": "search", "query": "manifest", "limit": 20}`, `{"action": "promotion_plan", "id": 1}`, `{"action": "mark-reviewed", "id": 1}`
- Denied examples: `{"execute": true}`, `{"install": true}`, `{"runtime_allowed": true}`
- Audit log behavior: record action, limit, caller, channel, and decision.
- Timeout behavior: 5 seconds.
