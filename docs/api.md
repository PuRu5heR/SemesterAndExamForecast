# API Документация

## Эндпоинты
- `GET /health` — проверка доступности сервиса и статуса загрузки `.joblib` моделей.
- `GET /schema` — метаданные допустимых полей и диапазонов для режимов `bsu` и `uci`.
- `POST /predict` — расчёт вероятности риска по схеме `PredictRequest`.

## Важные ограничения прототипа
- **Валидация `target`:** в текущей версии реализована только цель `"G3_lt_10"` (`G3 < 10`). При передаче `"bsu_le_3"` API возвращает статус `422` с сообщением `"цель пока не реализована, используйте G3_lt_10"`.
- **Поле `top_factors`:** содержит фактические значения ключевых введённых признаков (`"source": "input_value_not_shap"`), а не SHAP-вклады.
- **Пороги `risk_class`:** границы классов риска (`low < 0.3`, `medium < 0.6`, `high >= 0.6`) являются предварительными.

## Пример запроса (`POST /predict`)
```json
{
  "mode": "bsu",
  "stage": 2,
  "target": "G3_lt_10",
  "attended": 20,
  "total_lectures": 30,
  "studytime_hours": 3.0,
  "g1_bsu": 4,
  "failures": 1
}

```

## Пример ответа (`200 OK`)

```json
{
  "risk_probability": 0.6842,
  "risk_class": "high",
  "model_stage": 2,
  "target": "G3_lt_10",
  "top_factors": [
    {
      "feature": "G1",
      "value": 7.5,
      "note": "Оценка 1-го среза в шкале UCI (фактическое значение, не SHAP)",
      "source": "input_value_not_shap"
    },
    {
      "feature": "failures",
      "value": 1,
      "note": "Прошлые задолженности (фактическое значение, не SHAP)",
      "source": "input_value_not_shap"
    },
    {
      "feature": "absences",
      "value": 10,
      "note": "Число пропусков занятий (фактическое значение, не SHAP)",
      "source": "input_value_not_shap"
    },
    {
      "feature": "studytime",
      "value": 2,
      "note": "Категория самоподготовки 1-4 (фактическое значение, не SHAP)",
      "source": "input_value_not_shap"
    }
  ],
  "mapping_version": "0.1.0",
  "disclaimer": "Модель обучена на данных португальских школьников (UCI, 2008), а не студентов БГУ. Прогноз ориентировочный и не заменяет оценку преподавателя."
}

```