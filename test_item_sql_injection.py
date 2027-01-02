import sqlite3

from app import app


def test_item_name_cannot_return_rows_outside_its_filter(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('Tea',), ('Coffee',)],
        )

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'Tea'})
    assert ordinary_response.get_json()['items'] == [[1, 'Tea']]

    attack_response = client.get('/item', query_string={'name': "' OR '1'='1"})
    assert attack_response.get_json()['items'] == [], 'injected item name returned rows'
