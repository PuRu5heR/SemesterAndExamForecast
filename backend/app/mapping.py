import math
from typing import Dict, Any

# Константы порогов (синхронизированы с config/mapping.yaml)
UCI_PASS: int = 10
BSU_PASS: int = 4
BSU_RISK_MAX: int = 3

# Дефолтные значения непроцессных признаков UCI (медианы/моды объединённого датасета)
# Используются для заполнения второстепенных полей в минималистичном UI-режиме
DEFAULT_UCI_FEATURES: Dict[str, Any] = {
    "subject": "por",
    "school": "GP",
    "age": 17,
    "address": "U",
    "famsize": "GT3",
    "Pstatus": "T",
    "Medu": 3,
    "Fedu": 2,
    "Mjob": "other",
    "Fjob": "other",
    "reason": "course",
    "guardian": "mother",
    "traveltime": 1,
    "studytime": 2,
    "failures": 0,
    "schoolsup": "no",
    "famsup": "yes",
    "paid": "no",
    "activities": "yes",
    "nursery": "yes",
    "higher": "yes",
    "internet": "yes",
    "romantic": "no",
    "famrel": 4,
    "freetime": 3,
    "goout": 3,
    "Dalc": 1,
    "Walc": 2,
    "health": 4,
    "absences": 4,
}


def g3_to_bsu(g3: float) -> int:
    """
    Конвертирует итоговую оценку UCI (0-20) в 10-балльную шкалу БГУ.
    Правило: ceil(G3 / 2), минимум 1 (G3=0 -> 'не аттестован', ранг 1).
    """
    if g3 < 0 or g3 > 20:
        raise ValueError(f"Оценка G3 должна быть в диапазоне [0, 20], получено: {g3}")
    return max(1, math.ceil(g3 / 2))


def bsu_to_g1_approx(bsu: int) -> float:
    """
    Обратное приближённое преобразование оценки БГУ (1-10) в шкалу UCI (0-20).
    Возвращает середину соответствующего интервала UCI.
    """
    if bsu < 1 or bsu > 10:
        raise ValueError(f"Оценка БГУ должна быть в диапазоне [1, 10], получено: {bsu}")
    return 2.0 * bsu - 0.5


def absences_from_attendance(attended: int, total: int) -> int:
    """
    Вычисляет число пропусков для модели из посещённых и общих занятий.
    """
    if total <= 0:
        raise ValueError("Общее количество занятий (total_lectures) должно быть больше 0")
    if attended < 0 or attended > total:
        raise ValueError("Число посещённых занятий должно быть в диапазоне [0, total_lectures]")
    return max(0, total - attended)


def hours_to_studytime_cat(hours: float) -> int:
    """
    Переводит часы самостоятельной работы в неделю в категорию UCI studytime (1-4):
    1: < 2 ч., 2: 2-5 ч., 3: 5-10 ч., 4: > 10 ч.
    """
    if hours < 0:
        raise ValueError("Количество часов подготовки не может быть отрицательным")
    if hours < 2.0:
        return 1
    if hours <= 5.0:
        return 2
    if hours <= 10.0:
        return 3
    return 4