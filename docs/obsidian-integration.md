# Optional Obsidian MCP pilot (not installed)

Evaluate MCP Connector 3.3.0 at commit a145156a96bd9cead6a51107369bb96e3bb617b4 against its official source and license. First use a disposable fictional Vault. Pin release assets and hashes, inspect dependencies and network activity, require an explicit read-tool allowlist and test refusal of every write/command/network tool. A profile name alone does not prove read-only enforcement.

Do not install plugins, change global MCP configuration, authorize services or open listeners without owner approval. Never let plugin writes bypass Core locks, evidence validation or publication governance. The integration is optional and has not been locally compatibility-certified.

## Fixed-version installation plan (not executed)

Source: https://github.com/istefox/obsidian-mcp-connector/releases/tag/3.3.0 ; plugin ID mcp-tools-istefox; MIT. Verify release asset hash before approved installation. No asset is installed or approved by this report.

Official tagged docs describe an Obsidian-hosted loopback HTTP broker on 27200 and Vault listeners on 27201-27212, with per-Vault routes and per-client bearer tokens. Desktop mode needs Obsidian open. Optional embeddings/downloads, URL-fetch tools and update/install flows need separate egress inspection; it is not certified offline-only. Source review is not a live network capture.

Token allowed=null means no permission ceiling. Profiles are discovery behavior, not read-only authorization. Require an explicit read-tool allowlist and live refusal tests for direct writes, activation, malformed/absent policy, revoked token, cross-Vault routes and encoded traversal. Disable automatic client config rewriting and external-resource tools. Keep plugin settings containing secrets outside Git.

Coexistence uses separate client entries: jadesmemory (stdio, external config) and obsidian_notes_readonly (approved loopback route, environment-sourced token). Neither requires the other. Do not grant plugin writes around Core locks or governance. No port is opened in this development task. Windows Codex connectivity is documented upstream but not locally tested here.

Evidence: https://github.com/istefox/obsidian-mcp-connector/blob/3.3.0/README.md and packages/obsidian-plugin/src/features/adaptive-tool-loading/tokenPolicyStore.ts at that tag.
