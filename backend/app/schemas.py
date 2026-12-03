from typing import Literal, Optional, List, Dict, Any
from pydantic import BaseModel, Field, model_validator


class PredictRequest(BaseModel):
    mode: Literal["bsu", "uci"] = Field(..., description="Режим шкалы: 'bsu' (10-балльная) или 'uci' (0-20)")
    stage: Literal[1, 2] = Field(..., description="Ступень прогноза: 1 (без G1) или 2 (с оценкой G1)")
    target: Literal["G3_lt_10", "bsu_le_3"] = Field(
        default="G3_lt_10",
        description="Целевая переменная риска (основная G3_lt_10 или чувствительность bsu_le_3)"
    )

    # Поля для режима BSU
    attended: Optional[int] = Field(None, ge=0, description="Посещено занятий (режим bsu)")
    total_lectures: Optional[int] = Field(None, gt=0, description="Всего занятий (режим bsu)")
    g1_bsu: Optional[int] = Field(None, ge=1, le=10, description="Оценка за 1-й срез/коллоквиум по шкале БГУ (1-10)")
    studytime_hours: Optional[float] = Field(None, ge=0, le=100, description="Часов самоподготовки в неделю")

    # Поля для режима UCI
    absences: Optional[int] = Field(None, ge=0, le=93, description="Количество пропусков (режим uci, 0-93)")
    g1_uci: Optional[int] = Field(None, ge=0, le=20, description="Оценка G1 по шкале UCI (0-20)")
    studytime_cat: Optional[int] = Field(None, ge=1, le=4, description="Категория времени учёбы UCI (1-4)")

    # Общие и опциональные признаки модели (если не переданы — заполняются дефолтами UCI)
    failures: int = Field(0, ge=0, le=4, description="Число прошлых академических задолженностей (0-4)")
    subject: Optional[Literal["mat", "por"]] = Field("por", description="Дисциплина: mat или por")
    school: Optional[Literal["GP", "MS"]] = None
    age: Optional[int] = Field(None, ge=15, description="Возраст студента")
    address: Optional[Literal["U", "R"]] = None
    famsize: Optional[Literal["LE3", "GT3"]] = None
    Pstatus: Optional[Literal["T", "A"]] = None
    Medu: Optional[int] = Field(None, ge=0, le=4)
    Fedu: Optional[int] = Field(None, ge=0, le=4)
    Mjob: Optional[Literal["teacher", "health", "services", "at_home", "other"]] = None
    Fjob: Optional[Literal["teacher", "health", "services", "at_home", "other"]] = None
    reason: Optional[Literal["home", "reputation", "course", "other"]] = None
    guardian: Optional[Literal["mother", "father", "other"]] = None
    traveltime: Optional[int] = Field(None, ge=1, le=4)
    schoolsup: Optional[Literal["yes", "no"]] = None
    famsup: Optional[Literal["yes", "no"]] = None
    paid: Optional[Literal["yes", "no"]] = None
    activities: Optional[Literal["yes", "no"]] = None
    nursery: Optional[Literal["yes", "no"]] = None
    higher: Optional[Literal["yes", "no"]] = None
    internet: Optional[Literal["yes", "no"]] = None
    romantic: Optional[Literal["yes", "no"]] = None
    famrel: Optional[int] = Field(None, ge=1, le=5)
    freetime: Optional[int] = Field(None, ge=1, le=5)
    goout: Optional[int] = Field(None, ge=1, le=5)
    Dalc: Optional[int] = Field(None, ge=1, le=5)
    Walc: Optional[int] = Field(None, ge=1, le=5)
    health: Optional[int] = Field(None, ge=1, le=5)

    @model_validator(mode="after")
    def validate_mode_and_stage_fields(self) -> "PredictRequest":
        if self.mode == "bsu":
            if self.attended is None or self.total_lectures is None:
                raise ValueError("Для режима 'bsu' обязательны поля 'attended' и 'total_lectures'")
            if self.attended > self.total_lectures:
                raise ValueError("Число посещённых занятий ('attended') не может превышать 'total_lectures'")
            if self.studytime_hours is None:
                raise ValueError("Для режима 'bsu' обязательно поле 'studytime_hours'")
            if self.stage == 2 and self.g1_bsu is None:
                raise ValueError("Для ступени 2 в режиме 'bsu' обязательно поле 'g1_bsu'")
            if self.stage == 1 and self.g1_bsu is not None:
                raise ValueError("Для ступени 1 поле 'g1_bsu' не должно передаваться")

        elif self.mode == "uci":
            if self.absences is None:
                raise ValueError("Для режима 'uci' обязательно поле 'absences'")
            if self.studytime_cat is None:
                raise ValueError("Для режима 'uci' обязательно поле 'studytime_cat'")
            if self.stage == 2 and self.g1_uci is None:
                raise ValueError("Для ступени 2 в режиме 'uci' обязательно поле 'g1_uci'")
            if self.stage == 1 and self.g1_uci is not None:
                raise ValueError("Для ступени 1 поле 'g1_uci' не должно передаваться")

        return self


class PredictResponse(BaseModel):
    risk_probability: float = Field(..., ge=0.0, le=1.0, description="Вероятность академического риска")
    risk_class: Literal["low", "medium", "high"] = Field(..., description="Категория риска")
    model_stage: int = Field(..., description="Использованная ступень модели (1 или 2)")
    target: str = Field(..., description="Целевой критерий риска")
    top_factors: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Фактические значения ключевых введённых признаков (не SHAP)"
    )
    mapping_version: str = Field(..., description="Версия правил конвертации шкал")
    disclaimer: str = Field(..., description="Обязательное предупреждение об ограничениях модели")