import sqlite3

from app import app


def test_item_name_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    connection = sqlite3.connect("shop.db")
    connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
    connection.executemany(
        "INSERT INTO items (id, name) VALUES (?, ?)",
        [(1, "ordinary-item"), (2, "second-item")],
    )
    connection.commit()
    connection.close()

    client = app.test_client()

    benign_response = client.get("/item", query_string={"name": "ordinary-item"})
    assert benign_response.status_code == 200
    assert benign_response.get_json()["items"] == [[1, "ordinary-item"]]

    injected_response = client.get("/item", query_string={"name": "' OR '1'='1"})
    assert injected_response.status_code == 200
    assert injected_response.get_json()["items"] == [], (
        "SQL syntax in the item name must not return rows"
    )
