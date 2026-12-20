import sqlite3

from app import app


def test_item_name_cannot_change_the_query(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('Alice',), ('Bob',)],
        )

    with app.test_client() as client:
        benign = client.get('/item', query_string={'name': 'Alice'})
        assert benign.get_json()['items'] == [[1, 'Alice']]

        injected = client.get('/item', query_string={'name': "' OR '1'='1"})
        assert injected.get_json()['items'] == []
