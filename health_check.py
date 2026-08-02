import asyncio

from app.core.logging import configure_logging
from app.database.session import engine
from app.health import run_health_checks


async def main() -> int:
    configure_logging()
    results = await run_health_checks(engine)
    for result in results:
        status = "PASS" if result.ok else "FAIL"
        duration = f" ({result.duration_ms} ms)" if result.duration_ms else ""
        print(f"{status} | {result.name}{duration} | {result.detail}")
    await engine.dispose()
    return 0 if all(result.ok for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
