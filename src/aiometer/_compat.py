import sys
from contextlib import contextmanager
from typing import Generator

if sys.version_info < (3, 11):  # pragma: no cover
    from exceptiongroup import BaseExceptionGroup


@contextmanager
@contextmanager
def collapse_excgroups() -> Generator[None, None, None]:
    """Collapse nested ExceptionGroups into a single ExceptionGroup."""
    try:
        yield
    except BaseExceptionGroup as e:
        # Recursively collapse nested exception groups
        def collapse(group):
            if not isinstance(group, BaseExceptionGroup):
                return [group]
            
            result = []
            for exc in group.exceptions:
                result.extend(collapse(exc))
            
            return [BaseExceptionGroup(group.message, result)]
        
        new_exceptions = collapse(e)
        if len(new_exceptions) == 1:
            raise new_exceptions[0]
        else:
            raise BaseExceptionGroup(e.message, new_exceptions)
