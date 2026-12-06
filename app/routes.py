from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from .database import save_prediction
from .recommend import recommend_crops


router = APIRouter()

APP_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))

INPUT_RANGES = {
    "N_mg_kg": (5, 177),
    "P_mg_kg": (5, 100),
    "K_mg_kg": (5, 150),
    "temperature_C": (8, 42),
    "humidity_pct": (25, 98),
    "pH": (4.5, 8.5),
    "rainfall_mm_growing_season": (150, 2600),
    "soil_moisture_pct": (7, 61),
    "organic_carbon_pct": (0.2, 3.5),
    "electrical_conductivity_dS_m": (0.1, 2.49),
}


class CropInput(BaseModel):
    N_mg_kg: float
    P_mg_kg: float
    K_mg_kg: float
    temperature_C: float
    humidity_pct: float
    pH: float
    rainfall_mm_growing_season: float
    soil_moisture_pct: float
    organic_carbon_pct: float
    electrical_conductivity_dS_m: float
    soil_type: str
    irrigation: str
    season: str


def validate_input_ranges(inputs):
    for field, (minimum, maximum) in INPUT_RANGES.items():
        value = inputs.get(field)

        if value is None or str(value).strip() == "":
            raise ValueError(f"Please enter {field}.")

        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Please enter a valid number for {field}.")

        if not minimum <= number <= maximum:
            raise ValueError(
                f"{field} must be between {minimum} and {maximum}."
            )


def render_page(request: Request, template_name: str, **kwargs):
    context = {
        "request": request,
        "input_ranges": INPUT_RANGES,
        **kwargs,
    }
    return templates.TemplateResponse(
        request=request,
        name=template_name,
        context=context,
    )


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return render_page(request, "dashboard.html")


@router.get("/input", response_class=HTMLResponse)
async def input_page(request: Request):
    return render_page(
        request,
        "input.html",
        recommendations=None,
        error=None,
        location="",
        latitude="",
        longitude="",
    )


@router.post("/predict", response_class=HTMLResponse)
async def predict(request: Request):
    form = await request.form()
    inputs = dict(form)

    location = str(inputs.get("location", "")).strip()
    latitude = str(inputs.get("latitude", "")).strip()
    longitude = str(inputs.get("longitude", "")).strip()

    try:
        validate_input_ranges(inputs)
        recommendations = recommend_crops(inputs)
        save_prediction(inputs, recommendations)

        return render_page(
            request,
            "results.html",
            recommendations=recommendations,
        )

    except (ValueError, FileNotFoundError) as error:
        response = render_page(
            request,
            "input.html",
            recommendations=None,
            error=str(error),
            location=location,
            latitude=latitude,
            longitude=longitude,
        )
        response.status_code = 400
        return response


@router.post("/api/predict")
async def api_predict(data: CropInput):
    inputs = data.dict()

    try:
        validate_input_ranges(inputs)
        recommendations = recommend_crops(inputs)
        save_prediction(inputs, recommendations)

        return {"recommendations": recommendations}

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    except FileNotFoundError as error:
        raise HTTPException(status_code=500, detail=str(error))