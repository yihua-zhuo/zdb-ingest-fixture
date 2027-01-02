from app import app


def test_item_name_does_not_expand_the_query(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    import sqlite3

    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        conn.execute("INSERT INTO items (name) VALUES (?)", ("ordinary-item",))
        conn.execute("INSERT INTO items (name) VALUES (?)", ("hidden-item",))

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "ordinary-item"})
    assert ordinary_response.get_json()["items"] == [[1, "ordinary-item"]]

    attack = "' OR 1=1 -- "
    attack_response = client.get("/item", query_string={"name": attack})
    assert attack_response.get_json()["items"] == [], (
        "injected predicate must not return rows"
    )
