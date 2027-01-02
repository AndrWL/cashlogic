from enum import StrEnum
from pydantic import BaseModel

from pathlib import Path

from openai import OpenAI

from api.core.config import config
from api.db.models import Transaction

MODEL = "gpt-6-luna"
RULES = Path("docs/categories.md").read_text(encoding="utf-8")
PROMPT_V1 = f"""
You are a bank manager, and you need add this transaction in some category.
{RULES}"""

client = OpenAI(api_key=config.OPENAI_API_KEY.get_secret_value())


class Category(StrEnum):
    GROCERIES = "groceries"
    PHARMACY = "pharmacy"
    CAR = "car"
    SUBSCRIPTIONS = "subscriptions"
    ONLINE_SHOPPING = "online_shopping"
    TRANSFERS = "transfers"
    CASH = "cash"
    OTHER = "other"
    UNKNOWN = "unknown"
    CAFE = "cafe"

class CategoryResult(BaseModel):
    category: Category


def categorize(tx: Transaction) -> Category:
    response = client.responses.parse(
        model=MODEL,
        input=[
            {"role": "system", "content": PROMPT_V1},
            {
                "role": "user",
                "content": f"description - {tx.description}, amount - {tx.amount / 100}, mcc - {tx.mcc}, comment - {tx.comment}",
            }
        ],
        text_format=CategoryResult
    )

    if response.output_parsed is None:
        raise RuntimeError("model returned no result")

    return response.output_parsed.category


if __name__ == "__main__":
    samples = [
        Transaction(description="АТБ", mcc=5411, amount=-25000, comment=None),
        Transaction(description="Олена К.", mcc=4829, amount=-60000, comment=None),
        Transaction(description="ФОП Мельник", mcc=4829, amount=-85000, comment=None),
        Transaction(description="ФОП Мельник", mcc=4829, amount=-85000, comment="за навушники"),
    ]
    for tx in samples:
        print(tx.description, "|", tx.comment, "->", categorize(tx))