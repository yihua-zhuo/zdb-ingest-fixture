import sqlite3

from app import app


def test_stock_shelf_lookup_does_not_return_other_shelves(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE stock (id INTEGER, count INTEGER, shelf TEXT)')
        conn.executemany(
            'INSERT INTO stock (id, count, shelf) VALUES (?, ?, ?)',
            [(1, 17, 'A-1'), (2, 4, 'B-2')],
        )

    client = app.test_client()

    ordinary_response = client.get('/stock', query_string={'shelf': 'A-1'})
    assert ordinary_response.get_json()['stock'] == [[1, 17]]

    attack_response = client.get(
        '/stock', query_string={'shelf': "' OR '1'='1"}
    )
    assert attack_response.get_json()['stock'] == [], (
        'SQL injection returned stock from unrelated shelves'
    )
