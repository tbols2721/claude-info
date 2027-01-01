# claude-info: pipeline and maintenance runbook

This document records the repository-specific build, test, security, release and deployment contract. It complements [README.md](README.md) and [AGENTS.md](AGENTS.md).

**Configuration reviewed:** January 1, 2027; default branch main; source commit [c9294645f4d0](https://github.com/tbols2721/claude-info/tree/c9294645f4d04544c5a68bd6919123bc362457ff). The checked workflow/scripts and effective branch rules are the source of truth. This is configuration evidence, not a claim of successful execution on all platforms or external services by this documentation change.

## Architecture, inputs and responsibilities

This independent GNU Info converter makes public Claude, Claude API, MCP and Agent Skills documentation readable in a terminal; it is not an official upstream distribution. [sources.toml](sources.toml) configures only documented public sources; mirror/ contains the checked-in local Markdown snapshot. Python modules under src/claude_info discover/fetch public inputs, normalize page content, convert via Pandoc/Texinfo and index the manuals. CLI entry point is claude_info:main via pyproject.toml, with source-specific commands. Maintain native Info node names, menus, references, upstream attribution, source URL and code whitespace. [docs/design.md](docs/design.md), [docs/verification.md](docs/verification.md), [NOTICE.md](NOTICE.md) and [PRIVACY.md](PRIVACY.md) define provenance and safe operating scope.

Generated manuals, reports and diagnostic output stay under ignored build/; transient validators/update state under ignored .state/. Ordinary build reads the checked-in mirror, not a live provider, and does not use an AI API. Do not fetch authenticated/private pages, enter personal keys or silently update/delete upstream text. Mirror refresh needs explicit network access and review; an Info user's manual installation/timer are separate from repository CI.

## CI pipeline

[Tests](.github/workflows/check.yml) runs on push (all branch pushes), pull_request and workflow_dispatch. Default permissions contents:read; no publication or deploy/write job, no scheduled workflow. Both jobs run on Ubuntu 24.04.

| Job | Timeout | Gates |
| --- | --- | --- |
| tests | 15 min | Read-only checkout, redacted tracked-source secret scan, static policy self-test, exact public example baseline self-test; setup Python 3.12, apt Pandoc/Texinfo, checksum-verified uv 0.12.23 with no cache, locked audit of runtime and dev groups, uv sync --locked, uv run --locked pytest -q on offline fixtures. |
| CodeQL source analysis | 30 min | Python build-mode none, security-extended with full configured src/ scope and diff-informed queries disabled. Local SARIF with no database upload, high-severity/error gate. |

pytest covers CLI, normalization/diagrams/Texinfo/build, fetch and HTTP behavior with offline/synthetic fixtures, schemas and verification. This job does not automatically refresh upstream content, install a manual in a user directory, run a timer or publish to PyPI/GitHub releases. The tests are not proof of current upstream link availability. uv sees dependency advisories in the locked graph; no Python runtime dependencies are declared in pyproject.toml but the pytest dev group and locked project remain audited.

## Local build and verification

Requirements: Python 3.12+, uv, Pandoc 3.1+, GNU Texinfo 7, Git, Info and ripgrep (per README); first locked dependency installation can fetch packages. Use the committed snapshot in a separate checkout. CI's installed external tools are Ubuntu packages; they are not pinned as an immutable OS image.

~~~sh
uv sync --locked
uv audit --locked --preview-features audit-command
uv run --locked pytest -q
uv run --locked claude-info --help
uv run --locked claude-info build
uv run --locked claude-info verify
~~~

Build/verify can run offline after tools/dependencies/snapshot are available. These commands reproduce the actual local converter entry point, beyond fixture tests. A safe staged install can set CLAUDE_INFO_INSTALL_DIR to an isolated temporary directory, then use uv run claude-info install and GNU info with that directory explicitly selected. Do not install to someone's live Info path as part of a test. Normal users can follow README to build/install into their own directory, then read manuals with info; no sudo needed for the project build or user install. Operating system prerequisite installation is a separate user decision.

## Local update process and operational safety

The optional sync command fetches only configured public documentation. Review git status, source configuration, upstream content rights and attribution before refresh. Use a separate checkout for verification. Build and verify against the resulting local mirror and inspect the reports.

README documents uv run claude-info sync (optionally one source ID: claude-code, platform, api-python, api-cli, mcp, agent-skills); then build/verify/install. The combined update command can make local mirror commits on main. It does not push by default, unless explicitly enabled with --push or CLAUDE_INFO_PUSH=1; --no-push overrides. **Maintainers must use --no-push for this local workflow**, review produced changes in a separate branch, and use the protected PR process below. No CLI auto-push directly to upstream main as a workaround. Check remote/author identity before a local commit; do not include a user's filesystem paths or emails in public reports.

The optional timer is a systemd user timer installed only by explicit timer install; it runs daily with randomized delay and catches up after downtime. Installed service disables pushes; logs are local. status reports and journalctl --user logs help diagnose but may contain local information. Timer removal is explicit. Do not install/remove another user's timer or modify their manuals during CI or documentation.

Last-good pages are retained on fetch failures, with repeated 404 and shrinkage/deletion guards. Build failure leaves previously installed manual intact; verification problems produce nonzero update and successful other manuals may still install. Check each manual/report rather than assuming an all-or-nothing update. Inspect mirror diff and source attribution before any publish. No release artifact is generated or published by the CI workflow; manuals are built/installed locally from the checked snapshot.

## Security and secrets

- Full-SHA action pins, read-only checkout persist-credentials:false. [secret-scan.sh](.github/ci/secret-scan.sh) archives tracked HEAD, downloads Gitleaks 8.30.1 over HTTPS and verifies SHA-256, uses built-in default rules and ignores inline allow comments, redacts all findings into runner-local JSON. A scan error blocks.
- Because public mirrored documentation includes illustrative token/credential examples, check-mirror-examples.py validates a narrowly scoped existing-example baseline by exact rule/path/line SHA-256 and maximum count, not pattern suppression or a blanket mirror exclusion. Its self-test rejects changed lines, duplicated matches and matching examples outside their named mirror path. New findings fail; do not add unreviewed examples to baseline or copy raw matches into docs. Never commit real credentials.
- uv audit --locked --preview-features audit-command audits locked runtime/dev graph; a failing or unavailable audit must be investigated. Automated Python static analysis covers src only, not generated Info or mirrored prose; CodeQL severity >=7/error-level or invalid analysis fails local SARIF parser. No upload/database publication.
- None of these workflows references a custom repository secret; a public-doc sync must not use an API key or account. Do not disclose existing credentials, authorization headers, user logs/paths or hidden state. No provider calls are made by tests. The optional local push mode may use a maintainer's normal Git authentication, not a new CI key. This workflow does not audit OS packages or scan all Git history.

## Change control and effective protection

On January 1, 2027, the effective main rules required the GitHub Actions checks **tests**, **CodeQL source analysis** with strict up-to-date status policy, branch deletion and non-fast-forward protections. Pull requests and resolved review threads are required; the reported required approval count was zero. Maintainer review remains project policy, not a claim that a human approval is technically enforced.

Review the actual changed files, exact head SHA and current base. Require all applicable checks success on that exact candidate; if base/HEAD changes, rerun. Do not use an older passing run as approval. No missing or skipped required checks, no force-push, no administrative overrides, no scanner suppression. A release-only job expected to skip on PR is not itself a missing gate. Check the resulting main run separately. Rules may evolve; inspect current effective rules before publication.
## Evidence and recovery

Record exact base/head/merged SHA, Actions URL and failing step, redacted diagnostic output, tool version, what environment and fixture was used, and whether a release/install was actually performed. A passing source test does not imply live account/platform behavior or a successful deployment. Keep user data and credential values out of issues, logs, committed examples and artifacts. Do not weaken checks, rewrite tags or overwrite previously published assets to make a run pass. Preserve prior installed files until the new artifact is verified. Escalate a material operational or rights change for its own review.
