import sqlite3

from app import app


def test_item_name_cannot_change_the_sql_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'green tea'), (2, 'hidden item')],
        )

    client = app.test_client()

    ordinary = client.get('/item', query_string={'name': 'green tea'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['items'] == [[1, 'green tea']]

    attack = client.get('/item', query_string={'name': "' OR 1=1 -- "})
    assert attack.status_code < 500 and (
        attack.status_code != 200 or attack.get_json()['items'] == []
    ), 'SQL injection returned rows for a nonmatching item name'
