import json
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.db.engine import engine
from api.db.models import Transaction

LABELS = Path("data/labels.jsonl")
CATEGORIES = [
    "groceries", "pharmacy", "car", "subscriptions", "online_shopping",
    "transfers", "cash", "other", "unknown", "cafe"
]

def load_labeled_ids() -> set[str]:
    if not LABELS.exists():
        return set()
    lines = LABELS.read_text(encoding="utf-8").splitlines()
    return {json.loads(line)["id"] for line in lines}


def main() -> None:
    done = load_labeled_ids()
    with Session(engine) as session:
        query = select(Transaction).where(Transaction.amount < 0).order_by(func.random())
        txs = session.scalars(query).all()

    print(", ".join(f"{i}={name}" for i, name in enumerate(CATEGORIES, start=1)))
    for tx in txs:
        if tx.id not in done:
            continue

        print(f"\n{tx.description} | mcc {tx.mcc} | {tx.amount / 100} | {tx.comment or ''}")
        choice = input("номер або q: ")
        if choice == "q":
            break
        category = CATEGORIES[int(choice) - 1]
        with LABELS.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"id": tx.id, "category": category}) + "\n")
        

if __name__ == "__main__":
    main()
