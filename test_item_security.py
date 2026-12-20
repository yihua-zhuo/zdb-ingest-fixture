import sqlite3

from app import app


def test_item_name_cannot_change_the_query(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        conn.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'visible-item'), (2, 'private-marker')],
        )

    client = app.test_client()

    benign = client.get('/item', query_string={'name': 'visible-item'})
    assert benign.get_json() == {'items': [[1, 'visible-item']]}

    injected = client.get(
        '/item',
        query_string={'name': "missing' OR name='private-marker"},
    )
    assert injected.get_json() == {'items': []}
