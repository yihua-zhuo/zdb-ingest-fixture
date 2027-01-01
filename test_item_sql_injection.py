import sqlite3

from app import app


def test_item_name_cannot_change_the_query_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('Mug',), ('Tea',)],
        )

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'Mug'})
    assert ordinary_response.get_json()['items'] == [[1, 'Mug']]

    attack_response = client.get(
        '/item', query_string={'name': "' OR 1=1 --"}
    )
    assert attack_response.get_json()['items'] == [], (
        'SQL injection returned rows for a name that should match nothing'
    )
