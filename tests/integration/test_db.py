from sqlalchemy import text


def test_foreign_keys_ativadas(db_session):
    assert db_session.execute(text("PRAGMA foreign_keys")).scalar() == 1
