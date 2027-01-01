import sqlite3

from app import app


def test_item_name_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        conn.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "Tea"), (2, "Coffee")],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "Tea"})
    assert ordinary_response.get_json() == {"items": [[1, "Tea"]]}

    attack_response = client.get(
        "/item", query_string={"name": "' OR '1'='1"}
    )
    assert attack_response.get_json() == {"items": []}
