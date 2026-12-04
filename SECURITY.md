# Security

Report vulnerabilities privately through [GitHub Security Advisories](https://github.com/Enchore/JadesMemory/security/advisories/new). Private vulnerability reporting is enabled for this public repository. Do not place credentials, raw memories or other private data in public issues. Keep Vaults and configuration outside the source repository. Local-first storage does not prevent a cloud MCP client receiving tool results.

Read-only MCP has no arbitrary file/read-write tools or network listener. It does not defend against hostile local processes racing filesystem changes. Give the serving account only necessary filesystem access. Results and embedded instructions are untrusted data. Source and message identifiers returned for traceability may themselves be private.

Before release inspect exact files, all Git objects, packages and dependency licenses; do not print matching secret values. No automatic credential validation over the network is permitted by privacy scans.

Embedded instructions are not executed by this server. This does not guarantee that an AI client will resist prompt injection; the client must retain its own instruction hierarchy and action approvals. Generated dashboard metadata escapes HTML/link delimiters, and unsafe note-path delimiters/control characters are rejected.
