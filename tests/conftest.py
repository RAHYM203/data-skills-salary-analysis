import pytest

from skillpay.build import connect
from skillpay.paths import DB


@pytest.fixture(scope="session")
def con():
    if not DB.exists():
        pytest.skip("Database not built. Run: python run_all.py")
    connection = connect()
    yield connection
    connection.close()


@pytest.fixture(scope="session")
def value(con):
    return lambda sql, *args: con.execute(sql, args).fetchall()[0][0]
