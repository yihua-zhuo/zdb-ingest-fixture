import sqlite3

from app import app


def test_item_name_is_literal_or_explicitly_rejected(monkeypatch):
    real_connect = sqlite3.connect
    connections = []

    def connect_to_fixture(*args, **kwargs):
        connection = real_connect(':memory:')
        connection.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        connection.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'pencil'), (2, "O'Reilly"), (3, 'unrelated')],
        )
        connection.commit()
        connections.append(connection)
        return connection

    # Substitute only the database driver's connection boundary; execute real SQL.
    monkeypatch.setattr(sqlite3, 'connect', connect_to_fixture)
    try:
        with app.test_client() as client:
            ordinary = client.get('/item', query_string={'name': 'pencil'})
            assert ordinary.status_code == 200
            assert ordinary.get_json() == {'items': [[1, 'pencil']]}

            quoted = client.get('/item', query_string={'name': "O'Reilly"})
            assert quoted.status_code in (200, 400, 403, 422), (
                'A quoted item name must be treated as literal data or explicitly '
                f'rejected, not cause a SQL/server error (status {quoted.status_code})'
            )
            if quoted.status_code == 200:
                assert quoted.get_json() == {'items': [[2, "O'Reilly"]]}, (
                    'An accepted item name must match only its literal database value'
                )
    finally:
        for connection in connections:
            connection.close()
