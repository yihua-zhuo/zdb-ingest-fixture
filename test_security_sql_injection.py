import sqlite3

from app import app


def test_item_name_cannot_return_rows_outside_the_requested_name(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as connection:
        connection.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        connection.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('tea',), ('coffee',)],
        )

    client = app.test_client()

    ordinary = client.get('/item', query_string={'name': 'tea'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['items'] == [[1, 'tea']]

    attack = client.get('/item', query_string={'name': "' OR 1=1 -- "})
    assert attack.status_code >= 400 or attack.get_json().get('items') == [], (
        'SQL injection must not expose rows outside the requested item name'
    )
