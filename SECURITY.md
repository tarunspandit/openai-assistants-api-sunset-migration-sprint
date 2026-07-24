# Security and privacy

`assistants-sunset-audit` is a local, credential-free static scanner. It makes no network calls, does not import the scanned project, does not execute source code, does not follow symlinks, and skips common dependency, build, and version-control directories.

Reports intentionally exclude source snippets. They contain relative paths, line/column locations, rule metadata, and a deterministic fingerprint derived from file paths and SHA-256 digests. Review generated files before sharing them.

Do not scan code you are not authorized to review. Do not place credentials, production logs, customer data, private prompts, billing details, or unpublished vulnerabilities in a public issue or repository.

This project is a migration inventory aid, not a penetration-testing tool or compliance certification.
