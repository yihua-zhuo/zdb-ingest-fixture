import sqlite3

from app import app


def test_item_name_cannot_return_other_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('apple',), ('other-row-marker',)],
        )

    client = app.test_client()

    ordinary = client.get('/item', query_string={'name': 'apple'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['items'] == [[1, 'apple']]

    attacked = client.get('/item', query_string={'name': "' OR 1=1 --"})
    assert 'other-row-marker' not in attacked.get_data(as_text=True)
