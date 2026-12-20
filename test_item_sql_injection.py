import sqlite3

from app import app


def test_item_name_cannot_return_rows_from_other_tables(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.executescript(
            """
            CREATE TABLE items (id INTEGER, name TEXT);
            INSERT INTO items VALUES (1, 'widget');
            CREATE TABLE private_data (id INTEGER, marker TEXT);
            INSERT INTO private_data VALUES (2, 'private-marker');
            """
        )

    client = app.test_client()
    benign_response = client.get("/item", query_string={"name": "widget"})
    assert benign_response.status_code == 200
    assert benign_response.get_json()["items"] == [[1, "widget"]]

    injected_response = client.get(
        "/item",
        query_string={
            "name": "missing' UNION SELECT id, marker FROM private_data --"
        },
    )
    assert injected_response.status_code == 200
    assert "private-marker" not in str(injected_response.get_json()["items"]), (
        "injected marker was returned by /item"
    )
