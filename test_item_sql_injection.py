import sqlite3

from app import app


def test_item_name_is_treated_as_a_literal(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as connection:
        connection.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        connection.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'ordinary-widget'), (2, 'unrelated-item')],
        )

    client = app.test_client()

    ordinary = client.get('/item', query_string={'name': 'ordinary-widget'})
    assert ordinary.get_json() == {'items': [[1, 'ordinary-widget']]}

    attack = client.get('/item', query_string={'name': "' OR '1'='1"})
    assert attack.get_json() == {'items': []}, (
        'SQL metacharacters must be treated as a literal item name'
    )
