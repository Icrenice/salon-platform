"""Database connection (technical design §4)."""

from sqlalchemy import Engine, create_engine, make_url


def build_engine(database_url: str) -> Engine:
    # "postgresql://" does not say which driver to use; always choose psycopg.
    url = make_url(database_url).set(drivername="postgresql+psycopg")
    # pool_pre_ping: check a pooled connection before use, so a database
    # restart does not cause an error on the next request.
    return create_engine(url, pool_pre_ping=True)
