"""Feature flags: rules, rollouts, a command and a service."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("flagship")
except PackageNotFoundError:  # running from a checkout, not installed
    __version__ = "0+unknown"
