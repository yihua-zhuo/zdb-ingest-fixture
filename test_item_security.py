import sqlite3

from app import app


def test_item_name_cannot_change_the_query_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("Widget",), ("Private part",)],
        )

    client = app.test_client()
    ordinary = client.get("/item", query_string={"name": "Widget"})
    assert ordinary.get_json()["items"] == [[1, "Widget"]]

    injected_name = "' OR 1=1 -- "
    attacked = client.get("/item", query_string={"name": injected_name})
    assert attacked.get_json()["items"] == [], (
        "SQL injection returned rows outside the exact requested name"
    )
