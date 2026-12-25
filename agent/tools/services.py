from itertools import count
from typing import Literal

from ..data import SERVICES

_attempts = count(1)


def check_service(name: Literal["payroll", "email", "vpn"]) -> str:
    """Checks whether an internal service is up."""
    # Fails on purpose every other time, so the retry_on_failure middleware has something to do.
    if next(_attempts) % 2:
        raise ConnectionError("the service monitor did not answer")
    return f"{name}: {SERVICES[name]}"
