import sqlite3

from app import app


def test_item_name_filter_rejects_sql_injection(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('apple',), ('banana',)],
        )

    with app.test_client() as client:
        ordinary = client.get('/item', query_string={'name': 'apple'})
        assert ordinary.status_code == 200
        assert ordinary.get_json()['items'] == [[1, 'apple']]

        attack = client.get('/item', query_string={'name': "' OR 1=1 --"})
        attack_items = (attack.get_json(silent=True) or {}).get('items')
        assert (
            400 <= attack.status_code < 500
            or (attack.status_code == 200 and attack_items == [])
        ), 'SQL injection returned rows outside the requested item name'
