import sqlite3

from app import app


def test_item_routes_do_not_return_rows_for_injected_name(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('requested-item',), ('marker-from-other-item',)],
        )

    client = app.test_client()
    attack_input = "' OR 1=1 --"
    for route in ('/item', '/item2'):
        benign_response = client.get(route, query_string={'name': 'requested-item'})
        assert benign_response.get_json()['items'] == [[1, 'requested-item']]

        response = client.get(route, query_string={'name': attack_input})
        assert 'marker-from-other-item' not in response.get_data(as_text=True), (
            'item-name filter exposed an unrelated row'
        )
