# Algeria Reads v1.5 - Step 3 Windows Hotfix

This hotfix removes the unconditional `resource` import that prevents the bot
from starting on Windows.

Memory measurement now uses:

1. `psutil` when it is already installed.
2. Windows API on Windows.
3. `/proc/self/status` on Linux.
4. `resource` only on macOS, where it is supported.

No new dependency or database migration is required.
