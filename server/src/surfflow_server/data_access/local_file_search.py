# coding=utf-8
import sqlite3

MIN_VOTES = -3
MAX_VOTES = 3


def get_votes(conn: sqlite3.Connection, raw_path: str) -> int:
    row = conn.execute(
        'SELECT votes FROM file_votes WHERE raw_path = ?',
        (raw_path,)
    ).fetchone()
    return row[0] if row else 0


def get_votes_batch(conn: sqlite3.Connection, raw_paths: list[str]) -> dict[str, int]:
    if not raw_paths:
        return {}

    result = {}

    for start in range(0, len(raw_paths), 500):
        paths = raw_paths[start:start + 500]
        placeholders = ', '.join('?' for _ in paths)

        rows = conn.execute(
            f'''
            SELECT raw_path, votes
            FROM file_votes
            WHERE raw_path IN ({placeholders})
            ''',
            paths
        ).fetchall()

        result.update(rows)

    return result


def update_votes(conn: sqlite3.Connection, raw_path: str, delta: int) -> int:
    if delta not in (-1, 1):
        raise ValueError('delta must be -1 or 1')

    row = conn.execute('''
        INSERT INTO file_votes (raw_path, votes)
        VALUES (?, ?)
        ON CONFLICT(raw_path) DO UPDATE SET
            votes = MAX(?, MIN(?, file_votes.votes + excluded.votes)),
            updated_at = CURRENT_TIMESTAMP
        RETURNING votes
    ''', (
        raw_path,
        delta,
        MIN_VOTES,
        MAX_VOTES
    )).fetchone()

    votes = row[0]

    if votes == 0:
        conn.execute(
            'DELETE FROM file_votes WHERE raw_path = ?',
            (raw_path,)
        )

    return votes


def upvote(conn: sqlite3.Connection, raw_path: str) -> int:
    return update_votes(conn, raw_path, 1)


def downvote(conn: sqlite3.Connection, raw_path: str) -> int:
    return update_votes(conn, raw_path, -1)


def reset(conn: sqlite3.Connection, raw_path: str) -> int:
    conn.execute(
        'DELETE FROM file_votes WHERE raw_path = ?',
        (raw_path,)
    )
    return 0
