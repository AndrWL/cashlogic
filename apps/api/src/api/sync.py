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
    first_request: bool = True
    
    client_info: dict = fetch_client_info()
    client_info: MonoClientInfo = MonoClientInfo.model_validate(client_info)

    for index, account in enumerate(client_info.accounts):
        with Session(engine) as session:
            last = last_transaction_time(session=session, account_id=account.id)

        date_from = get_date_from(last=last, now=now)

        for start, stop in split_period(start=date_from, end=now):
            if not first_request:
                time.sleep(61)

            raw = fetch_statement(account_id=account.id, date_from=start, date_to=stop)
            transactions = [MonoTransaction.model_validate(item) for item in raw]
            first_request = False
    
            with Session(engine) as session:
                save_transactions(session, account.id, transactions=transactions)
                total = session.scalar(select(func.count()).select_from(Transaction))
                
                print(f"{account.type} {start:%d.%m}–{stop:%d.%m}: {len(transactions)}, у базі: {total}")   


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

def split_period(
    start: datetime, end: datetime
    ) -> list[tuple[datetime, datetime]]:
    windows: list[tuple[datetime, datetime]] = [] 

    while start < end:
        stop = min(start + timedelta(days=30), end)
        windows.append((start, stop))
        start = stop

    return windows

if __name__ == "__main__":
    sync_all()