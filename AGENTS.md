# Agent guide

Read README.md, NOTICE.md, PRIVACY.md and sources.toml before changing the converter.

- Python source is in src/; sources.toml and mirror/ define the documented input and attribution. Keep the GNU Info menus, cross-references, node names and code blocks valid and preserve upstream license notices. Do not invent or silently alter upstream content.
- Use Python 3.12+, uv, Pandoc and GNU Texinfo as documented. Run `uv sync --locked` and `uv run --locked pytest -q`; audit with `uv audit --locked --preview-features audit-command`. Test conversions using offline synthetic fixtures.
- Keep mirror refreshes explicit and separate from ordinary tests. Do not fetch authenticated pages, write credentials, print private content, or install a manual into the user's live Info directory without authorization. Keep lockfiles, secret-scan and CodeQL checks intact.
