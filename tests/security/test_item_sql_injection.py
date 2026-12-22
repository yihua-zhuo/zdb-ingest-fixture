import sqlite3

from app import app


def test_item_name_cannot_return_a_different_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.execute('INSERT INTO items (name) VALUES (?)', ('marker',))

    client = app.test_client()
    response = client.get('/item', query_string={'name': "missing' OR name='marker"})

    assert response.status_code == 200
    assert response.get_json()['items'] == []
