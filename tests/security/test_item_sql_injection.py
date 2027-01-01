import sqlite3

from app import app


def test_item_name_cannot_return_unrequested_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        connection.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("apple",), ("pear",)],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "apple"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()["items"] == [[1, "apple"]]

    attack_response = client.get(
        "/item", query_string={"name": "apple' OR '1'='1"}
    )
    assert attack_response.status_code == 200
    assert attack_response.get_json()["items"] == [], (
        "injected name must not return items outside the exact name match"
    )
