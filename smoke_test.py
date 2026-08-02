from __future__ import annotations

import asyncio

from app.admin.services.smoke_test_service import SmokeTestService
from app.core.logging import configure_logging


async def _main() -> int:
    report = await SmokeTestService().run()
    print(f"Smoke tests: {report.passed} passed, {report.failed} failed ({report.elapsed_ms} ms)")
    for item in report.results:
        print(f"{'PASS' if item.ok else 'FAIL'} | {item.name} | {item.detail}")
    return 1 if report.failed else 0


if __name__ == "__main__":
    configure_logging()
    raise SystemExit(asyncio.run(_main()))
