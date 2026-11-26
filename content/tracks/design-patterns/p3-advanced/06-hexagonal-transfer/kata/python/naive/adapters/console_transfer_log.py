from domain.model import Transfer


class ConsoleTransferLog:
    """Driven adapter: prints transfers, as the old code did."""

    def record(self, transfer: Transfer) -> None:
        print(f"transferred {transfer.debited_cents} from {transfer.from_id} to {transfer.to_id}")
