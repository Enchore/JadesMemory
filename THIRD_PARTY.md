# Third-party dependencies and notices

JadesMemory: MIT. Copyright (c) 2026 Enchore Jade. Dependency licenses remain their own. No dependency code/binaries are vendored in this source tree or JadesMemory wheel. Installers obtain upstream packages separately. Redistributors that bundle dependencies must retain upstream copyrights, licenses and NOTICE files.

Windows x64 / CPython 3.11 reproducible dependency plus test/build/installer set. Artifact hashes: constraints/windows-py311.lock. Other platforms need their own reviewed resolution.

| Package | Version | Upstream license | License/notice files in wheel |
|---|---|---|---:|
| annotated-types | 0.7.0 | License :: OSI Approved :: MIT License | 1 |
| anyio | 4.14.2 | MIT | 1 |
| attrs | 25.4.0 | MIT | 1 |
| certifi | 2026.10.18 | MPL-2.0 | 1 |
| cffi | 2.0.0 | MIT | 2 |
| click | 8.3.1 | BSD-3-Clause | 1 |
| colorama | 0.4.6 | License :: OSI Approved :: BSD License | 1 |
| cryptography | 51.0.1 | Apache-2.0 OR BSD-3-Clause | 3 |
| h11 | 0.16.0 | MIT | 1 |
| httpcore | 1.0.9 | BSD-3-Clause | 1 |
| httpx | 0.28.1 | BSD-3-Clause | 1 |
| httpx-sse | 0.4.3 | MIT | 1 |
| idna | 3.15 | BSD-3-Clause | 1 |
| jsonschema | 4.26.0 | MIT | 1 |
| jsonschema-specifications | 2025.9.1 | MIT | 1 |
| mcp | 1.30.0 | MIT | 1 |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | 5 |
| pip | 26.3 | MIT | 44 |
| portalocker | 3.2.0 | BSD-3-Clause | 1 |
| pycparser | 3.0 | BSD-3-Clause | 1 |
| pydantic | 2.13.4 | MIT | 1 |
| pydantic_core | 2.46.4 | MIT | 1 |
| pydantic-settings | 2.14.2 | MIT | 1 |
| PyJWT | 2.15.0 | MIT | 2 |
| python-dotenv | 1.2.2 | BSD-3-Clause | 1 |
| python-multipart | 0.0.31 | Apache-2.0 | 1 |
| pywin32 | 311 | PSF | 4 |
| PyYAML | 6.0.3 | MIT | 1 |
| referencing | 0.37.0 | MIT | 1 |
| rpds-py | 0.30.0 | MIT | 1 |
| setuptools | 84.1.0 | MIT | 19 |
| sse-starlette | 3.3.2 | BSD-3-Clause | 2 |
| starlette | 1.3.1 | BSD-3-Clause | 1 |
| typing_extensions | 4.15.0 | PSF-2.0 | 1 |
| typing-inspection | 0.4.2 | MIT | 1 |
| tzdata | 2025.3 | Apache-2.0 | 2 |
| uvicorn | 0.41.0 | BSD-3-Clause | 1 |
| wheel | 0.46.2 | MIT | 1 |

## Native components

Reviewed native wheels: cffi, cryptography, pydantic_core, pywin32, PyYAML, rpds-py. Cryptography 51.0.1 binds OpenSSL 4.1.1 in the inspected official Windows wheel. Native extension license files are present. The cryptography wheel lists its Apache/BSD licenses but does not separately inventory every bundled Rust/OpenSSL notice; a complete notice collection is required before rebundling such dependencies. No native dependencies are rebundled here. This review is not formal machine-code verification.

Certifi is MPL-2.0; pywin32 uses PSF terms; cryptography is Apache-2.0 OR BSD-3-Clause. These terms remain applicable to those components and are not replaced by the project MIT license. Review tooling pip-audit/detect-secrets (Apache-2.0) is separate and not a runtime dependency.
