import sqlite3

import pytest

from app import app


@pytest.mark.parametrize('route', ['/item', '/item2'])
def test_item_lookup_name_cannot_return_another_item(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as connection:
        connection.execute(
            'CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)'
        )
        connection.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'requested-item'), (2, 'outside-item-marker')],
        )

    client = app.test_client()
    benign_response = client.get(route, query_string={'name': 'requested-item'})

    assert benign_response.status_code == 200
    assert benign_response.get_json() == {
        'items': [[1, 'requested-item']],
    }

    attack_name = "requested-item' OR name='outside-item-marker"
    response = client.get(route, query_string={'name': attack_name})

    assert response.status_code < 500
    assert 'outside-item-marker' not in response.get_data(as_text=True)
