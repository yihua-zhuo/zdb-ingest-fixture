import sqlite3

from app import app


def test_item_name_does_not_change_the_query(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("apple",), ("private-marker",)],
        )

    client = app.test_client()

    ordinary = client.get("/item", query_string={"name": "apple"})
    assert ordinary.status_code == 200
    assert ordinary.get_json()["items"] == [[1, "apple"]]

    attack = client.get("/item", query_string={"name": "' OR 1=1 -- "})
    assert attack.status_code == 200
    assert attack.get_json()["items"] == []
