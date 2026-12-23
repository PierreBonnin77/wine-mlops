import pytest
from fastapi.testclient import TestClient

from webhook import create_webhook

TOKEN = "secret-de-test"


@pytest.fixture
def deploys():
    return []


@pytest.fixture
def client(deploys):
    return TestClient(create_webhook(TOKEN, lambda: deploys.append("run")))


@pytest.mark.parametrize("headers", [{}, {"X-Token": "faux"}])
def test_refuses_call_without_the_right_token(client, deploys, headers):
    assert client.post("/deploy", headers=headers).status_code == 401
    assert deploys == []


def test_right_token_starts_a_deployment(client, deploys):
    assert client.post("/deploy", headers={"X-Token": TOKEN}).status_code == 202
    assert deploys == ["run"]


def test_refuses_to_start_without_a_token():
    with pytest.raises(ValueError):
        create_webhook("", lambda: None)
