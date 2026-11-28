import asyncio

def async_delay(duriation: int):
    loop = asyncio.get_event_loop()
    future = loop.create_future()