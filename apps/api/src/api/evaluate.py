import json

from pathlib import Path
from api.labeling import LABELS

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.db.engine import engine
from api.db.models import Transaction

from api.categorize import categorize

from collections import Counter

PREDICTED = Path("data/predictions_v2.jsonl")


def load_labels(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}

    lines = path.read_text(encoding="utf-8").splitlines()

    return {
        json.loads(line)["id"]: json.loads(line)["category"]
        for line in lines
    }


def main():
    predicted = load_labels(path=PREDICTED)
    
    with Session(engine) as session:
        query = select(Transaction).where(Transaction.amount < 0).order_by(func.random())
        txs = session.scalars(query).all()
    
    for tx in txs:
        if tx.id not in predicted:
           category = categorize(tx)

           print(f"mcc - {tx.mcc} amount - {tx.amount}")

           with PREDICTED.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"id": tx.id, "category": category}) + "\n")

    done = load_labels(path=LABELS)
    predicted = load_labels(path=PREDICTED)

    for tx in txs:
        if tx.id in done and tx.id in predicted:
            if done[tx.id] != predicted[tx.id]:
                print(f"Description {tx.description}, mcc - {tx.mcc}, sum uah - {tx.amount / 100}, comment - {tx.comment}, A select - {done[tx.id]}, M select - {predicted[tx.id]}.")


    result = accuracy(
        gold=done,
        predicted=predicted
    )
    print(f"result of evaluation - {result}")        

    pairs = mismatches(load_labels(LABELS), load_labels(PREDICTED))
    for (expected, got), count in pairs.most_common():
        print(f"{count:3}  {expected} -> {got}")


def accuracy(gold: dict[str, str], predicted: dict[str, str]) -> float:
    result: float = 0

    for key, value in gold.items():
        if key in predicted and predicted[key] == value:
            result += 1


    return result / len(gold)


def mismatches(gold: dict[str, str], predicted: dict[str, str]) -> Counter[tuple[str, str]]:
    return Counter(
        (gold[key], predicted[key])
        for key in gold
        if key in predicted and gold[key] != predicted[key]
    )


if __name__ == "__main__":
    main()