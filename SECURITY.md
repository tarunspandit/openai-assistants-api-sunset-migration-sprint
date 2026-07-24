# Security and privacy

`assistants-sunset-audit` is a local, credential-free static scanner. It makes no network calls, does not import or execute the scanned project, rejects a symlinked root, does not follow nested symlinks, and skips common dependency, build, VCS, and lockfile paths.

Reports intentionally exclude source snippets and matched values. They contain relative paths, line/column locations, rule/workstream metadata, recommendations, and a deterministic fingerprint derived from relative paths and SHA-256 file digests. SARIF additionally includes stable location fingerprints. These outputs can still reveal repository structure; review them before sharing or uploading to hosted code-scanning services.

Default controls:

- maximum 10,000 supported source files
- maximum 1,000,000 bytes per file
- incomplete scans exit `3`
- output files are replaced atomically
- evaluation manifests reject duplicate keys, non-standard JSON constants, unknown rules, path traversal, and symlinks

These are resource and integrity controls, not a sandbox. Scan only code you are authorized to review. Do not place credentials, production logs, customer data, private prompts, billing details, or unpublished vulnerabilities in a public issue or repository.

This project is a migration inventory aid, not a penetration-testing tool, malware scanner, legal opinion, or compliance certification. Report suspected vulnerabilities privately to the repository owner without including secrets or third-party private data.
