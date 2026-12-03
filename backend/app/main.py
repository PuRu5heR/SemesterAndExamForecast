from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from backend.app.schemas import PredictRequest, PredictResponse
from backend.app.model_loader import ModelRegistry
from backend.app.predictor import StudentPredictor, DISCLAIMER_TEXT

registry = ModelRegistry()
predictor = StudentPredictor(registry)


@asynccontextmanager
async def lifespan(app: FastAPI):
    registry.load_models()
    yield


app = FastAPI(
    title="Student Performance Predictor",
    version="0.1.0",
    description="API прогнозирования академического риска студента (адаптация UCI -> БГУ)",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = "; ".join([f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()])
    return JSONResponse(status_code=422, content={"detail": errors})


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": f"Внутренняя ошибка сервера: {str(exc)}"})


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "model_version": registry.config.get("mapping_version", "0.1.0"),
        "stage1_loaded": registry.stage1_model is not None,
        "stage2_loaded": registry.stage2_model is not None,
    }


@app.get("/schema")
async def get_schema():
    return {
        "mapping_version": registry.config.get("mapping_version", "0.1.0"),
        "disclaimer": DISCLAIMER_TEXT,
        "modes": {
            "bsu": {
                "description": "Адаптированный ввод для 10-балльной системы БГУ",
                "fields": {
                    "attended": {"type": "int", "min": 0, "required": True},
                    "total_lectures": {"type": "int", "min": 1, "required": True},
                    "studytime_hours": {"type": "float", "min": 0, "required": True},
                    "failures": {"type": "int", "min": 0, "max": 4, "default": 0},
                    "g1_bsu": {"type": "int", "min": 1, "max": 10, "required_for_stage": 2},
                },
            },
            "uci": {
                "description": "Прямой ввод в шкале датасета UCI Student Performance",
                "fields": {
                    "absences": {"type": "int", "min": 0, "max": 93, "required": True},
                    "studytime_cat": {"type": "int", "min": 1, "max": 4, "required": True},
                    "failures": {"type": "int", "min": 0, "max": 4, "default": 0},
                    "g1_uci": {"type": "int", "min": 0, "max": 20, "required_for_stage": 2},
                },
            },
        },
    }


@app.post("/predict", response_model=PredictResponse)
async def predict_risk(payload: PredictRequest):
    return predictor.predict(payload)