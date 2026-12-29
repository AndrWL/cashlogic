from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.db.models import Transaction
from api.mono.models import MonoTransaction


def save_transactions(
    session: Session, account_id: str, transactions: list[MonoTransaction]
) -> None:
    if not transactions:
        return

    rows = [{**tx.model_dump(), "account_id": account_id} for tx in transactions]
    stmt = insert(Transaction).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=["id"],
        set_={
            "hold": stmt.excluded.hold,
            "amount": stmt.excluded.amount,
            "mcc": stmt.excluded.mcc,
            "operation_amount": stmt.excluded.operation_amount,
            "commission_rate": stmt.excluded.commission_rate,
            "cashback_amount": stmt.excluded.cashback_amount,
            "balance": stmt.excluded.balance,
            "receipt_id": stmt.excluded.receipt_id,
            "description": stmt.excluded.description,
            "comment": stmt.excluded.comment,
        },
    )
    session.execute(stmt)
    session.commit()


if __name__ == "__main__":
    import json
    from pathlib import Path

    from sqlalchemy import func, select

    from api.db.engine import engine

    client_info = json.loads(Path("data/client_info.json").read_text(encoding="utf-8"))
    account_id = client_info["accounts"][0]["id"]

    raw = json.loads(Path("data/statement.json").read_text(encoding="utf-8"))
    transactions = [MonoTransaction.model_validate(item) for item in raw]

    with Session(engine) as session:
        save_transactions(session, account_id, transactions)
        total = session.scalar(select(func.count()).select_from(Transaction))

    print(f"у файлі: {len(transactions)}, у базі: {total}")