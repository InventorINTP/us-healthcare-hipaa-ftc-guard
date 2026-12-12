"""Apify Actor entry point."""
import asyncio
import os

from apify import Actor

from app import engine

ENV = {}


async def main() -> None:
    async with Actor:
        data = await Actor.get_input() or {}
        for field, env in ENV.items():
            if data.get(field):
                os.environ[env] = data[field]
        try:
            result = await asyncio.to_thread(lambda: engine.check(data["text"], data.get("context", "review_reply")))
        except (KeyError, ValueError) as exc:
            await Actor.fail(status_message=f"Invalid input: {exc}")
            return
        await Actor.push_data(result)


asyncio.run(main())
