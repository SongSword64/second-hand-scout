# Contributing

SecondHandScout extension software is licensed under [MPL-2.0](LICENSE). See [the software notice](SOFTWARE-NOTICE.txt) and [the separate geographic data notice](DATA-NOTICE.txt). Discuss proposed contributions with the maintainer before submitting code.

Start with AGENTS.md and docs/EXTENSION-PLAYBOOK.md. Open an issue describing intent, acceptance criteria and constraints. Use a branch and PR, include focused regression tests and update CHANGELOG.md and CHROMEWEBSTORE.md. Run node test.cjs and python test_browser.py (see README and CI). Distinguish mock tests from real Chrome tests. Never include seller personal information, cookies, tokens, private URLs or browsing history. Do not bypass marketplace access restrictions.

Release: update manifest version and changelog, obtain maintainer approval, merge passing PR, then create matching v-prefixed tag. CI produces a runtime-only archive and checksum; store submission is manual.
