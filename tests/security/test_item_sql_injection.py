import sqlite3

from app import app


def test_item_name_does_not_return_rows_through_sql_injection(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('tea',), ('coffee',)],
        )

    client = app.test_client()

    ordinary = client.get('/item', query_string={'name': 'tea'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['items'] == [[1, 'tea']]

    attack = client.get('/item', query_string={'name': "' OR 1=1 -- "})
    assert (
        attack.status_code != 200 or attack.get_json()['items'] == []
    ), 'injected name returned rows outside its literal match'
