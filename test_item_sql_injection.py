import sqlite3

from app import app


def test_item_name_cannot_return_other_rows(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "tea"), (2, "coffee")],
        )

    with app.test_client() as client:
        ordinary = client.get("/item", query_string={"name": "tea"})
        assert ordinary.status_code == 200
        assert ordinary.get_json() == {"items": [[1, "tea"]]}

        attack = client.get("/item", query_string={"name": "' OR 1=1 --"})

    assert attack.status_code < 500, "injected item name caused a server error"
    assert (
        attack.status_code >= 400 or attack.get_json() == {"items": []}
    ), "injected item name returned rows"
