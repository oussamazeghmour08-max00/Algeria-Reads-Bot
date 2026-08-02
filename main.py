import asyncio

from app.bot import run_bot


def main() -> None:
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        print("تم إيقاف البوت.")


if __name__ == "__main__":
    main()