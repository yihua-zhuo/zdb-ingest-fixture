import sqlite3

from app import app


def test_item_name_with_apostrophe_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [("O'Reilly",), ('Unrelated item',)],
        )

    client = app.test_client()
    benign_response = client.get('/item', query_string={'name': 'Unrelated item'})
    assert benign_response.status_code == 200
    assert benign_response.get_json() == {'items': [[2, 'Unrelated item']]}

    response = client.get('/item', query_string={'name': "O'Reilly"})

    assert response.status_code in (200, 400, 422), (
        'quoted item input caused an unhandled SQL error'
    )
    if response.status_code == 200:
        assert response.get_json() == {'items': [[1, "O'Reilly"]]}
