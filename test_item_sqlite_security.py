import sqlite3

import pytest

from app import app


@pytest.fixture
def shop_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as connection:
        connection.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        connection.execute('INSERT INTO items VALUES (?, ?)', (1, "O'Brien"))


@pytest.mark.parametrize('path', ['/item', '/item2'])
def test_item_lookup_treats_apostrophe_as_data(path, shop_database):
    response = app.test_client().get(path, query_string={'name': "O'Brien"})

    assert response.status_code == 200
    assert response.get_json() == {'items': [[1, "O'Brien"]]}
