import sqlite3

from app import app


def test_item_name_cannot_return_unmatched_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("tea",), ("unrelated-item-marker",)],
        )

    client = app.test_client()

    ordinary = client.get("/item", query_string={"name": "tea"})
    assert ordinary.status_code == 200
    assert ordinary.get_json()["items"] == [[1, "tea"]]

    attack = client.get("/item", query_string={"name": "' OR 1=1 --"})
    assert "unrelated-item-marker" not in attack.get_data(as_text=True), (
        "SQL injection returned an unrelated item"
    )
