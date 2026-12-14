"""Python client for the wattnet API.

from wattnet.client import WattnetClient

client = WattnetClient(token="...")
# or: client = WattnetClient(client_id="...", client_secret="...")

df = client.get_generation(zone="ES")

For asyncio applications use `AsyncWattnetClient` (DataFrames) or
`AsyncWattnetRawClient` (raw JSON, no pandas).

The base install only provides `WattnetRawClient`. The DataFrame clients need the
`pandas` extra and the async clients need the `async` extra.
"""

from importlib import import_module
from importlib.metadata import version
from importlib.util import find_spec
from typing import TYPE_CHECKING, Any

from wattnet.client.exceptions import (
    AuthenticationError,
    ConfigurationError,
    WattnetAPIError,
    WattnetError,
)
from wattnet.client.raw_client import WattnetRawClient

__version__ = version("wattnet-client")

if TYPE_CHECKING:  # pragma: no cover
    from wattnet.client.async_client import AsyncWattnetClient
    from wattnet.client.async_raw_client import AsyncWattnetRawClient
    from wattnet.client.client import WattnetClient


# Clients that need optional dependencies, and the module that defines each one.
_OPTIONAL_CLIENTS = {
    "WattnetClient": "client",
    "AsyncWattnetClient": "async_client",
    "AsyncWattnetRawClient": "async_raw_client",
}
_EXTRAS = {"pandas": "pandas", "aiohttp": "async"}


def __getattr__(name: str) -> Any:
    """Import clients with optional dependencies only when they are used."""
    if name not in _OPTIONAL_CLIENTS:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    try:
        module = import_module(f"{__name__}.{_OPTIONAL_CLIENTS[name]}")
    except ModuleNotFoundError as error:
        if error.name not in _EXTRAS:
            raise
        # Name both at once, or installing one would only reveal the other.
        both = name == "AsyncWattnetClient"
        extra = "pandas,async" if both else _EXTRAS[error.name]
        raise ImportError(
            f'{name} needs {error.name}: pip install "wattnet-client[{extra}]"'
        ) from error
    return getattr(module, name)


__all__ = [
    "__version__",
    "WattnetRawClient",
    "WattnetError",
    "AuthenticationError",
    "WattnetAPIError",
    "ConfigurationError",
]

# `import *` must not fail when an optional dependency is missing.
if find_spec("pandas"):
    __all__ += ["WattnetClient"]
if find_spec("aiohttp"):
    __all__ += ["AsyncWattnetRawClient"]
    if find_spec("pandas"):
        __all__ += ["AsyncWattnetClient"]
