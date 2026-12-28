# coding=utf-8
from surfflow_server.config import SURFFLOW_DB
from surfflow_server.data_access.database import connect_db
from surfflow_server.data_access.local_file_search import get_votes, get_votes_batch, upvote, downvote, reset


def get_file_votes(raw_path: str):
    with connect_db(SURFFLOW_DB) as db_conn:
        return get_votes(db_conn, raw_path)


def get_file_votes_batch(raw_paths: list[str]):
    with connect_db(SURFFLOW_DB) as db_conn:
        return get_votes_batch(db_conn, raw_paths)


def upvote_file(raw_path: str):
    with connect_db(SURFFLOW_DB) as db_conn:
        return upvote(db_conn, raw_path)


def downvote_file(raw_path: str):
    with connect_db(SURFFLOW_DB) as db_conn:
        return downvote(db_conn, raw_path)


def reset_file_votes(raw_path: str):
    with connect_db(SURFFLOW_DB) as db_conn:
        return reset(db_conn, raw_path)


if __name__ == '__main__':
    print(get_file_votes('/Users/andersc/Downloads/to_read/赵林/西方哲学史讲演录 (赵林, 2023).epub'))
