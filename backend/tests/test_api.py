import copy
import numpy as np
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app, registry


class DummyModel:
    def predict_proba(self, X):
        return np.array([[0.25, 0.75]])


@pytest.fixture
def restore_registry_state():
    orig_s1 = registry.stage1_model
    orig_s2 = registry.stage2_model
    orig_config = copy.deepcopy(registry.config)
    try:
        yield
    finally:
        registry.stage1_model = orig_s1
        registry.stage2_model = orig_s2
        registry.config = orig_config


def test_health_endpoint():
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_predict_valid_and_invalid(restore_registry_state):
    registry.stage1_model = DummyModel()
    registry.stage2_model = DummyModel()

    client = TestClient(app)

    valid_payload = {
        "mode": "bsu",
        "stage": 2,
        "attended": 18,
        "total_lectures": 30,
        "studytime_hours": 2.5,
        "g1_bsu": 4,
        "failures": 1,
    }
    res_ok = client.post("/predict", json=valid_payload)
    assert res_ok.status_code == 200
    data = res_ok.json()
    assert "risk_probability" in data
    assert data["risk_probability"] == 0.75
    assert data["risk_class"] == "high"
    assert data["target"] == "G3_lt_10"

    invalid_payload = {"mode": "bsu", "stage": 2, "attended": 50, "total_lectures": 30, "studytime_hours": 2.0}
    res_err = client.post("/predict", json=invalid_payload)
    assert res_err.status_code == 422


def test_predict_unimplemented_target_returns_422(restore_registry_state):
    registry.stage1_model = DummyModel()
    client = TestClient(app)

    payload = {
        "mode": "bsu",
        "stage": 1,
        "target": "bsu_le_3",
        "attended": 20,
        "total_lectures": 30,
        "studytime_hours": 3.0,
        "failures": 0,
    }
    res = client.post("/predict", json=payload)
    assert res.status_code == 422
    assert "цель пока не реализована, используйте G3_lt_10" in res.json()["detail"]