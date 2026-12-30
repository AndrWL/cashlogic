from sqlalchemy.orm import Session
from sqlalchemy import func, select

from api.mono.client import fetch_client_info, fetch_statement
from api.mono.models import MonoClientInfo, MonoTransaction

from api.db.importer import save_transactions
from api.db.engine import engine
from api.db.models import Transaction

from datetime import datetime, timedelta, UTC

import time


def sync_all() -> None:
    now = datetime.now(UTC)

    client_info: dict = fetch_client_info()
    client_info: MonoClientInfo = MonoClientInfo.model_validate(client_info)

    for index, account in enumerate(client_info.accounts):
        if index > 0:
            time.sleep(61)

        with Session(engine) as session:
            last = last_transaction_time(session=session, account_id=account.id)

        date_from = get_date_from(last=last, now=now)
        raw = fetch_statement(account_id=account.id, date_from=date_from, date_to=now)
        transactions = [MonoTransaction.model_validate(item) for item in raw]

        with Session(engine) as session:
            save_transactions(session, account.id, transactions=transactions)
            total = session.scalar(select(func.count()).select_from(Transaction))

        print(f"{account.type}: {len(transactions)}, у базі: {total}")    


def last_transaction_time(session: Session, account_id: str) -> datetime | None:
    return session.scalar(
        select(func.max(Transaction.time)).where(Transaction.account_id == account_id)
    )

def get_date_from(last: datetime | None, now: datetime) -> datetime:
    month_ago = timedelta(days=30)

    if last is None:
        return now - month_ago

    hold_days = timedelta(days=3)  

    return last - hold_days


if __name__ == "__main__":
    sync_all()