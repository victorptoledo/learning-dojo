"""The accounts, in a global dict that every module reads and writes directly."""

from domain.model import Account

ACCOUNTS: dict[str, Account] = {}
