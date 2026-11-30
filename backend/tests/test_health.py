from fastapi.testclient import TestClient

from mira_backend.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unknown_route_returns_404() -> None:
    response = client.get("/does-not-exist")

    assert response.status_code == 404


def test_unreachable_database_falls_back_to_memory(monkeypatch) -> None:
    import asyncio

    from mira_backend.services import container as services
    from mira_backend.services.driver_repository import InMemoryDriverRepository, PostgresDriverRepository

    async def refuse(self) -> None:
        raise TimeoutError("pool initialization incomplete")

    monkeypatch.setattr(PostgresDriverRepository, "open", refuse)
    monkeypatch.setattr(services.get_settings(), "database_url", "postgresql://paused.example/db")

    asyncio.run(services.startup())

    assert isinstance(services.container().repo, InMemoryDriverRepository)
