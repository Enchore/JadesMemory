# Privacy and release gates

Real user data, credentials, paths, source identifiers, caches, checkpoints and journals belong outside this repository. Fixtures must be fictional and reproducible. Ignore rules are supplementary only.

Before any release: review an exact file whitelist; scan secrets without network verification; review personal identifiers with private rules kept outside the repository; inspect all Git objects and commit metadata; inspect packages, docs and artifacts; verify licenses and dependency inventory. Scans must not print matched secret values. Review CI logs before publication.

This is a local candidate, not an approved public release. A successful unit test is not a completed privacy audit.
