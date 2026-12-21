import sqlite3

from app import app


def test_item_name_cannot_change_sql_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    connection = sqlite3.connect('shop.db')
    connection.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
    connection.executemany(
        'INSERT INTO items (name) VALUES (?)',
        [('apple',), ('pear',)],
    )
    connection.commit()
    connection.close()

    client = app.test_client()
    ordinary = client.get('/item', query_string={'name': 'apple'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['items'] == [[1, 'apple']]

    injected = client.get('/item', query_string={'name': "' OR 1=1 --"})
    if injected.status_code == 200:
        no_rows_returned = injected.get_json()['items'] == []
    else:
        no_rows_returned = 400 <= injected.status_code < 500
    assert no_rows_returned, 'injected name returned rows'
