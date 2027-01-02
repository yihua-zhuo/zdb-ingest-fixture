import sqlite3

from app import app


def test_item_name_does_not_return_other_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('Tea',), ('Marker item',)],
        )

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'Tea'})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()['items'] == [[1, 'Tea']]

    attack_response = client.get('/item', query_string={'name': "' OR 1=1 --"})
    securely_rejected = 400 <= attack_response.status_code < 500
    safely_queried = (
        attack_response.status_code == 200
        and attack_response.get_json()['items'] == []
    )
    assert securely_rejected or safely_queried, (
        'Injected item name returned rows outside the requested name: '
        f'{attack_response.get_data(as_text=True)}'
    )
