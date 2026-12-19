import sqlite3

from app import app


def test_item_routes_do_not_allow_predicate_injection(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        connection.execute("INSERT INTO items (name) VALUES (?)", ("ordinary item",))

    client = app.test_client()
    benign_results = {}
    injected_results = {}
    injected_name = "' OR '1'='1"

    for route in ("item", "item2"):
        benign_response = client.get(f"/{route}", query_string={"name": "ordinary item"})
        benign_results[route] = benign_response.json["items"]

        injected_response = client.get(f"/{route}", query_string={"name": injected_name})
        injected_results[route] = injected_response.json["items"]

    expected_benign_result = [[1, "ordinary item"]]
    assert all(result == expected_benign_result for result in benign_results.values())
    assert all(not result for result in injected_results.values()), (
        f"SQL injection returned items from {injected_results}"
    )
