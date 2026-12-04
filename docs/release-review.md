# Release review procedure

This is a public, reproducible checklist, not an internal audit transcript.

1. Freeze the intended version, dependency constraints and exact file list.
2. Run bounded synthetic tests and clean-environment wheel/sdist installation tests.
3. Review security boundaries, platform skips, dependency advisories and license notices.
4. Generate release-files.json: hash each intended source file except the manifest itself. Verify the manifest separately; never embed a self hash.
5. Scan source, unpacked distributions and every Git object. Keep real-user identifier rules and internal findings outside the repository. Zero findings are not proof of zero risk.
6. Confirm commit identity, a fresh history, reviewed file tree, clean worktree and intended remote. Private repositories and real Vaults must never be submodules or runtime dependencies.
7. Run Windows/macOS/Linux CI on a separately approved development remote. Review logs and artifacts before any public release.
8. Obtain explicit publication approval; local commits do not authorize remote creation, upload, visibility changes or package publishing.

Keep internal reports, raw scanner output, local paths, usernames and private operational information outside the source tree. Use fictional examples and source identifiers only. A changed file invalidates its recorded hash and must be reviewed again.
