import sqlite3

from app import app


def test_stock_lookup_does_not_return_rows_from_other_shelves(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute(
            "CREATE TABLE stock "
            "(id INTEGER PRIMARY KEY, shelf TEXT NOT NULL, count INTEGER NOT NULL)"
        )
        connection.executemany(
            "INSERT INTO stock (shelf, count) VALUES (?, ?)",
            [("A1", 4), ("B2", 9)],
        )

    client = app.test_client()

    ordinary = client.get("/stock", query_string={"shelf": "A1"})
    assert ordinary.status_code == 200
    assert ordinary.get_json()["stock"] == [[1, 4]]

    attack = client.get("/stock", query_string={"shelf": "' OR '1'='1"})
    attack_body = attack.get_json(silent=True)
    rejected = 400 <= attack.status_code < 500
    returned_no_rows = (
        attack.status_code == 200
        and attack_body is not None
        and attack_body.get("stock") == []
    )
    assert rejected or returned_no_rows, (
        "injected shelf returned rows from other shelves"
    )
