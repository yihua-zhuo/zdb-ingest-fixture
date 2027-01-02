import sqlite3

from app import app


def test_item_name_cannot_change_the_query_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as connection:
        connection.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        connection.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'pear'), (2, 'plum')],
        )

    client = app.test_client()
    ordinary_response = client.get('/item', query_string={'name': 'pear'})
    assert ordinary_response.get_json()['items'] == [[1, 'pear']]

    attack_response = client.get(
        '/item', query_string={'name': "missing' OR 1=1 -- "}
    )
    assert attack_response.status_code != 200 or (
        attack_response.get_json()['items'] == []
    ), 'injected name returned unrelated item rows'
