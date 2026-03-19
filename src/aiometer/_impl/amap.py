from contextlib import asynccontextmanager
from typing import (
    Any,
    AsyncContextManager,
    AsyncIterable,
    AsyncIterator,
    Awaitable,
    Callable,
    Literal,
    Optional,
    Sequence,
    Tuple,
    cast,
    overload,
)

import anyio
from anyio.streams.memory import MemoryObjectReceiveStream, MemoryObjectSendStream

from .._compat import collapse_excgroups
from .run_on_each import run_on_each
from .types import T, U


@overload
def amap(
    async_fn: Callable[[T], Awaitable[U]],
    args: Sequence[T],
    *,
    max_at_once: Optional[int] = None,
    max_per_second: Optional[float] = None,
    _include_index: Literal[False] = False,
) -> AsyncContextManager[AsyncIterable[U]]:
    ...  # pragma: no cover


@overload
def amap(
    async_fn: Callable[[T], Awaitable[U]],
    args: Sequence[T],
    *,
    max_at_once: Optional[int] = None,
    max_per_second: Optional[float] = None,
    _include_index: Literal[True],
) -> AsyncContextManager[AsyncIterable[Tuple[int, U]]]:
    ...  # pragma: no cover


# Wrap decorator usage so we can properly type this as returning an async context
# manager. (The `AsyncIterator` annotation is correct here, but confusing to type
# checkers on the client side.)
@asynccontextmanager
async def amap(async_fn: Callable[[Any], Awaitable], args: Sequence, *,
    max_at_once: Optional[int]=None, max_per_second: Optional[float]=None,
    _include_index: bool=False) -> AsyncContextManager[AsyncIterable]:
    
    send_stream: MemoryObjectSendStream
    receive_stream: MemoryObjectReceiveStream
    
    async with anyio.create_memory_object_stream(0) as (send_stream, receive_stream):
        indexed_args = list(enumerate(args))
        
        async def process_item(indexed_item: Tuple[int, Any]) -> None:
            index, item = indexed_item
            result = await async_fn(item)
            if _include_index:
                await send_stream.send((index, result))
            else:
                await send_stream.send(result)
        
        await run_on_each(
            process_item,
            indexed_args,
            max_at_once=max_at_once,
            max_per_second=max_per_second,
        )
        
        yield receive_stream
