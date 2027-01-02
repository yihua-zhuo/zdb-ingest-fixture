import sqlite3

from app import app


def test_item_name_cannot_return_rows_outside_the_name_filter(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    connection = sqlite3.connect('shop.db')
    try:
        connection.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        connection.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'visible item'), (2, 'restricted marker')],
        )
        connection.commit()
    finally:
        connection.close()

    client = app.test_client()
    ordinary_response = client.get('/item', query_string={'name': 'visible item'})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json() == {'items': [[1, 'visible item']]}

    attack = "' OR 1=1 --"
    attack_response = client.get('/item', query_string={'name': attack})
    rejected = attack_response.status_code in (400, 403)
    filtered = (
        attack_response.status_code == 200
        and attack_response.get_json() == {'items': []}
    )
    assert rejected or filtered, (
        'SQL injection returned rows outside the requested item filter'
    )
