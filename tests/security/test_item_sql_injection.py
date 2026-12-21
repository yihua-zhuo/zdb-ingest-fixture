import sqlite3

from app import app


def test_item_name_cannot_return_unmatched_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        connection.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("Cedar",), ("Maple",)],
        )

    client = app.test_client()
    benign_response = client.get("/item", query_string={"name": "Cedar"})
    attack_response = client.get("/item", query_string={"name": "' OR '1'='1"})

    assert benign_response.get_json()["items"] == [[1, "Cedar"]]
    assert (
        attack_response.get_json()["items"] == []
    ), "injected name returned unmatched rows"
