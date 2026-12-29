from datetime import datetime

from sqlalchemy import BOOLEAN, BigInteger, Boolean, DateTime, Integer, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    type_annotation_map = { str: Text }


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    description: Mapped[str] = mapped_column(Text)
    time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    mcc: Mapped[int] = mapped_column(Integer)
    amount: Mapped[int] = mapped_column(BigInteger)
    operation_amount: Mapped[int] = mapped_column(BigInteger)
    currency_code: Mapped[int] = mapped_column(Integer)
    commission_rate: Mapped[int | None] = mapped_column(BigInteger)
    cashback_amount: Mapped[int | None] = mapped_column(BigInteger)
    balance: Mapped[int] = mapped_column(BigInteger)
    hold: Mapped[bool] = mapped_column(Boolean)
    receipt_id: Mapped[str | None] = mapped_column(Text)
    account_id: Mapped[str] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(Text)
    category_source: Mapped[str | None] = mapped_column(Text)
    comment: Mapped[str | None]


if __name__ == "__main__":
    from sqlalchemy import select
    from sqlalchemy.orm import Session

    from api.db.engine import engine

    with Session(engine) as session:
        for tx in session.scalars(select(Transaction)):
            print(tx.id, tx.amount, tx.receipt_id)