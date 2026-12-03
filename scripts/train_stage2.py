"""
Обучение модели Ступени 2 (с признаком G1; без G2, G3 и sex).
Используется GradientBoostingClassifier с балансировкой классов через
compute_sample_weight("balanced", y) при обучении (fit).
"""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, recall_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.class_weight import compute_sample_weight

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"

GROUP_COLS = [
    "school", "sex", "age", "address", "famsize", "Pstatus",
    "Medu", "Fedu", "Mjob", "Fjob", "reason", "nursery", "internet"
]

# Для Ступени 2 сохраняем G1, но по-прежнему исключаем G2, G3 и sex
DROP_COLS_STAGE2 = ["G2", "G3", "sex", "Student_ID"]


def load_and_prepare_data() -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    mat_path = DATA_DIR / "student-mat.csv"
    por_path = DATA_DIR / "student-por.csv"

    if not mat_path.exists() or not por_path.exists():
        raise FileNotFoundError(
            f"Файлы данных не найдены в {DATA_DIR}. "
            "Запустите python scripts/download_data.py для скачивания или справки."
        )

    df_mat = pd.read_csv(mat_path, sep=";")
    df_mat["subject"] = "mat"

    df_por = pd.read_csv(por_path, sep=";")
    df_por["subject"] = "por"

    df = pd.concat([df_mat, df_por], ignore_index=True)
    df = df[df["G3"] > 0].reset_index(drop=True)

    groups = df[GROUP_COLS].astype(str).agg("_".join, axis=1)
    y = (df["G3"] < 10).astype(int)

    cols_to_drop = [c for c in DROP_COLS_STAGE2 if c in df.columns]
    X = df.drop(columns=cols_to_drop)

    return X, y, groups


def build_pipeline(X: pd.DataFrame) -> Pipeline:
    cat_cols = X.select_dtypes(include=["object", "category"]).columns.tolist()
    num_cols = [c for c in X.columns if c not in cat_cols]

    # Явная проверка, что разбиение на числовые и категориальные признаки покрывает все колонки X
    covered = set(cat_cols + num_cols)
    expected = set(X.columns)
    assert covered == expected, f"Непокрытые колонки в X: {expected - covered}"

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
        ],
        remainder="passthrough",
    )

    clf = GradientBoostingClassifier(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=4,
        min_samples_leaf=10,
        random_state=42,
    )

    return Pipeline(steps=[("preprocessor", preprocessor), ("classifier", clf)])


def main() -> None:
    print("=== Обучение модели Ступени 2 (с оценкой G1) ===")
    X, y, groups = load_and_prepare_data()
    print(f"Размер выборки после фильтрации G3 > 0: {len(X)} строк, уникальных групп: {groups.nunique()}")

    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    roc_aucs, pr_aucs, recalls = [], [], []

    for fold, (train_idx, val_idx) in enumerate(cv.split(X, y, groups), start=1):
        X_train, y_train = X.iloc[train_idx], y.iloc[train_idx]
        X_val, y_val = X.iloc[val_idx], y.iloc[val_idx]
        sample_weights = compute_sample_weight("balanced", y_train)

        pipe = build_pipeline(X_train)
        pipe.fit(X_train, y_train, classifier__sample_weight=sample_weights)

        y_proba = pipe.predict_proba(X_val)[:, 1]
        y_pred = (y_proba >= 0.5).astype(int)

        roc_aucs.append(roc_auc_score(y_val, y_proba))
        pr_aucs.append(average_precision_score(y_val, y_proba))
        recalls.append(recall_score(y_val, y_pred))

    print("5-Fold StratifiedGroupKFold (Stage 2):")
    print(f"  ROC-AUC : {np.mean(roc_aucs):.4f} ± {np.std(roc_aucs):.4f}")
    print(f"  PR-AUC  : {np.mean(pr_aucs):.4f} ± {np.std(pr_aucs):.4f}")
    print(f"  Recall  : {np.mean(recalls):.4f} ± {np.std(recalls):.4f}")

    full_weights = compute_sample_weight("balanced", y)
    final_pipeline = build_pipeline(X)
    final_pipeline.fit(X, y, classifier__sample_weight=full_weights)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = MODELS_DIR / "stage2.joblib"
    joblib.dump(final_pipeline, out_path)
    print(f"Модель успешно сохранена: {out_path}")


if __name__ == "__main__":
    main()