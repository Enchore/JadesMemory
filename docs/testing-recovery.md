# Test and recovery

Run python -B scripts/run_tests.py. The suite has a 180-second outer subprocess deadline, a 60-second stdio scenario deadline and 10-second request deadlines. SDK transport closes stdin and terminates a non-responsive server; the outer runner kills only its own process tree if the suite hangs. A synthetic timeout regression verifies this path. No real Vault is used.

Restricted execution environments can block child-process operations. A timeout or skipped test is not a passing result. Keep diagnostic output and local environment details outside the repository; do not remove deadlines to hide failures.

Windows symlinks may require privileges. Windows junction escape, simulated reparse flags, ADS, UNC and traversal tests provide additional checks. Native symlink escape tests have passed hosted Windows, macOS and Linux CI; CI requires them rather than accepting privilege skips. Only the Windows-specific junction test is skipped on macOS/Linux. Local concurrent malicious directory replacement (TOCTOU) is outside the current boundary: OS account permissions must protect the Vault.

Journal recovery refuses conflicting edits; replay recognizes an already-applied payload. No permanent deletion is performed. Exclusion is pending note remediation, not a claim of comprehensive erasure.
