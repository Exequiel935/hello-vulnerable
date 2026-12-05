from app import app


def test_hello():
    client = app.test_client()
    r = client.get("/hello?name=TEST")
    assert r.status_code == 200
    assert b"TEST" in r.data
