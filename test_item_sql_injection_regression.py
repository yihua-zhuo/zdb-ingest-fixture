import sqlite3

import pytest

from app import app


@pytest.mark.parametrize('path', ['/item', '/item2'])
def test_item_name_is_treated_as_a_literal_value(path, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('Alice',), ("O'Reilly",)],
        )

    response = app.test_client().get(path, query_string={'name': "O'Reilly"})

    assert response.status_code == 200
    assert response.get_json() == {'items': [[2, "O'Reilly"]]}
