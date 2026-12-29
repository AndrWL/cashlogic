from sqlalchemy import URL, create_engine, text, true

from api.core.config import config

url = URL.create(
    drivername="postgresql+psycopg",
    username=config.POSTGRES_USER,
    password=config.POSTGRES_PASSWORD.get_secret_value(),
    host="localhost",
    port=5432,
    database=config.POSTGRES_DB,
)

engine = create_engine(url, hide_parameters=true)

if __name__ == "__main__":
    with engine.connect() as conn:
        count = conn.execute(text("SELECT COUNT(*) FROM transactions")).scalar_one()
        print(count)