import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from api.db.engine import engine
from api.db.models import Transaction
from api.evaluate import PREDICTED, load_labels
from api.labeling import CATEGORIES, LABELS

CAFE_MCC = {5811, 5812, 5813, 5814}

if __name__ == "__main__":
    gold, predicted = load_labels(LABELS), load_labels(PREDICTED)
    with Session(engine) as session:
        txs = session.scalars(select(Transaction).where(Transaction.amount < 0)).all()

    print(", ".join(f"{i}={name}" for i, name in enumerate(CATEGORIES, start=1)))
    for tx in txs:
        label = gold.get(tx.id)
        if label is None or (tx.mcc not in CAFE_MCC and label == predicted.get(tx.id)):
            continue
        print(f"\n{tx.description} | mcc {tx.mcc} | {tx.amount / 100} | {tx.comment or ''} | зараз: {label}")
        choice = input("Enter = лишити, номер = змінити: ")
        if choice:
            with LABELS.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"id": tx.id, "category": CATEGORIES[int(choice) - 1]}) + "\n")
