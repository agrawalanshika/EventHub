from pathlib import Path
from secrets import token_hex

password = token_hex(32)
url = f"postgresql+psycopg://postgres:{password}@127.0.0.1:55482/eventhub"
settings = {
    "POSTGRES_PASSWORD": password,
    "DATABASE_URL": url,
    "TEST_DATABASE_URL": url + "_test",
    "JWT_SECRET": token_hex(48),
}
with Path(".env").open("x") as out:
    for line in Path(".env.example").read_text().splitlines():
        if not line.strip():
            continue
        key, _, default = line.partition("=")
        print(key + "=" + settings.get(key, default), file=out)
