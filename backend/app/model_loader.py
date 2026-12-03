import os
from pathlib import Path
from typing import Dict, Any, Optional
import joblib
import yaml

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_MODEL_DIR = BASE_DIR / os.getenv("MODEL_DIR", "models")
CONFIG_PATH = BASE_DIR / "config" / "mapping.yaml"


def load_mapping_config(config_path: Path = CONFIG_PATH) -> Dict[str, Any]:
    if not config_path.exists():
        return {
            "mapping_version": "0.1.0-fallback",
            "thresholds": {"uci_pass": 10, "bsu_pass": 4, "bsu_risk_max": 3},
            "risk_class": {"low": 0.3, "high": 0.6},
        }
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


class ModelRegistry:
    """
    Хранилище обученных пайплайнов (.joblib) и конфигурации маппинга.
    Примечание: расчёт SHAP-вкладов здесь не выполняется (следующий этап работы).
    """

    def __init__(self, model_dir: Path = DEFAULT_MODEL_DIR):
        self.model_dir = Path(model_dir)
        self.stage1_model: Optional[Any] = None
        self.stage2_model: Optional[Any] = None
        self.config: Dict[str, Any] = load_mapping_config()

    def load_models(self) -> None:
        s1_path = self.model_dir / "stage1.joblib"
        s2_path = self.model_dir / "stage2.joblib"

        if s1_path.exists():
            self.stage1_model = joblib.load(s1_path)
        if s2_path.exists():
            self.stage2_model = joblib.load(s2_path)

    def get_model(self, stage: int) -> Any:
        if stage == 1:
            if self.stage1_model is None:
                self.load_models()
            if self.stage1_model is None:
                raise FileNotFoundError(
                    f"Модель ступени 1 не найдена по пути {self.model_dir / 'stage1.joblib'}. "
                    "Запустите: python scripts/train_stage1.py"
                )
            return self.stage1_model

        if stage == 2:
            if self.stage2_model is None:
                self.load_models()
            if self.stage2_model is None:
                raise FileNotFoundError(
                    f"Модель ступени 2 не найдена по пути {self.model_dir / 'stage2.joblib'}. "
                    "Запустите: python scripts/train_stage2.py"
                )
            return self.stage2_model

        raise ValueError(f"Неподдерживаемая ступень модели: {stage}")