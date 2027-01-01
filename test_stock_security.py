import sqlite3

from app import app


def test_stock_shelf_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute(
            "CREATE TABLE stock ("
            "id INTEGER PRIMARY KEY, shelf TEXT NOT NULL, count INTEGER NOT NULL)"
        )
        conn.executemany(
            "INSERT INTO stock (id, shelf, count) VALUES (?, ?, ?)",
            [(1, "north", 7), (2, "south", 11)],
        )

    client = app.test_client()

    ordinary_response = client.get("/stock", query_string={"shelf": "north"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json() == {"stock": [[1, 7]]}

    attack_response = client.get(
        "/stock", query_string={"shelf": "north' OR '1'='1"}
    )
    assert (
        attack_response.status_code != 200
        or attack_response.get_json() == {"stock": []}
    )
