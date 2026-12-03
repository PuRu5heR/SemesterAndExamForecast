from typing import Dict, Any, List
import pandas as pd
from backend.app.schemas import PredictRequest, PredictResponse
from backend.app.mapping import (
    DEFAULT_UCI_FEATURES,
    absences_from_attendance,
    bsu_to_g1_approx,
    hours_to_studytime_cat,
)
from backend.app.model_loader import ModelRegistry

DISCLAIMER_TEXT = (
    "Модель обучена на данных португальских школьников (UCI, 2008), а не студентов БГУ. "
    "Прогноз ориентировочный и не заменяет оценку преподавателя."
)


class StudentPredictor:
    def __init__(self, registry: ModelRegistry):
        self.registry = registry

    def _prepare_features(self, request: PredictRequest) -> pd.DataFrame:
        # Важно: при добавлении новых полей UCI их необходимо прописать и в DEFAULT_UCI_FEATURES
        # (в backend/app/mapping.py), и в явной ветке присваивания ниже — иначе новое поле
        # не попадёт в DataFrame и молча не подхватится при формировании признаков.
        features: Dict[str, Any] = DEFAULT_UCI_FEATURES.copy()

        request_dict = request.model_dump(exclude_none=True)
        for key in DEFAULT_UCI_FEATURES:
            if key in request_dict:
                features[key] = request_dict[key]

        features["failures"] = request.failures

        if request.mode == "bsu":
            features["absences"] = absences_from_attendance(
                request.attended, request.total_lectures
            )
            features["studytime"] = hours_to_studytime_cat(request.studytime_hours)
            if request.stage == 2 and request.g1_bsu is not None:
                features["G1"] = bsu_to_g1_approx(request.g1_bsu)
        else:
            features["absences"] = request.absences
            features["studytime"] = request.studytime_cat
            if request.stage == 2 and request.g1_uci is not None:
                features["G1"] = float(request.g1_uci)

        return pd.DataFrame([features])

    def _classify_risk(self, prob: float) -> str:
        risk_cfg = self.registry.config.get("risk_class", {"low": 0.3, "high": 0.6})
        if prob < risk_cfg["low"]:
            return "low"
        if prob < risk_cfg["high"]:
            return "medium"
        return "high"

    def _extract_top_factors(self, request: PredictRequest, features_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Возвращает фактические значения ключевых введённых признаков (не SHAP-вклады;
        SHAP планируется подключить на следующем этапе).
        """
        row = features_df.iloc[0]
        factors = [
            {
                "feature": "failures",
                "value": int(row["failures"]),
                "note": "Прошлые задолженности (фактическое значение, не SHAP)",
                "source": "input_value_not_shap",
            },
            {
                "feature": "absences",
                "value": int(row["absences"]),
                "note": "Число пропусков занятий (фактическое значение, не SHAP)",
                "source": "input_value_not_shap",
            },
            {
                "feature": "studytime",
                "value": int(row["studytime"]),
                "note": "Категория самоподготовки 1-4 (фактическое значение, не SHAP)",
                "source": "input_value_not_shap",
            },
        ]
        if request.stage == 2 and "G1" in row:
            factors.insert(
                0,
                {
                    "feature": "G1",
                    "value": round(float(row["G1"]), 1),
                    "note": "Оценка 1-го среза в шкале UCI (фактическое значение, не SHAP)",
                    "source": "input_value_not_shap",
                },
            )
        return factors

    def predict(self, request: PredictRequest) -> PredictResponse:
        # Вариант (а): отклоняем нереализованную цель с 422 вместо подмены метки в ответе,
        # поскольку модели обучены только на бинарной цели G3 < 10 ("G3_lt_10").
        if request.target != "G3_lt_10":
            raise ValueError("цель пока не реализована, используйте G3_lt_10")

        model = self.registry.get_model(request.stage)
        features_df = self._prepare_features(request)

        proba = float(model.predict_proba(features_df)[0][1])
        proba = round(max(0.0, min(1.0, proba)), 4)

        risk_class = self._classify_risk(proba)
        mapping_version = str(self.registry.config.get("mapping_version", "0.1.0"))

        return PredictResponse(
            risk_probability=proba,
            risk_class=risk_class,
            model_stage=request.stage,
            target="G3_lt_10",
            top_factors=self._extract_top_factors(request, features_df),
            mapping_version=mapping_version,
            disclaimer=DISCLAIMER_TEXT,
        )