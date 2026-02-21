"""Calendar conversion API endpoints."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import date
from src.services.calendar_converter import CalendarConverter
from src.utils.trace_logging import trace_execution, log_api_request

router = APIRouter(prefix="/api/calendar", tags=["calendar"])


class HinduToGregorianRequest(BaseModel):
    month: str
    day: int


class GregorianToHinduRequest(BaseModel):
    date: str


class HinduToGregorianResponse(BaseModel):
    gregorian_date: str
    hindu_month: str
    hindu_day: int


class GregorianToHinduResponse(BaseModel):
    hindu_month: str
    hindu_day: int
    gregorian_date: str


@router.post("/hindu-to-gregorian", response_model=HinduToGregorianResponse)
async def convert_hindu_to_gregorian(request: HinduToGregorianRequest):
    """Convert Hindu calendar date to Gregorian calendar."""
    try:
        gregorian_date = CalendarConverter.hindu_to_gregorian(
            request.month, request.day
        )
        return HinduToGregorianResponse(
            gregorian_date=gregorian_date.isoformat(),
            hindu_month=request.month,
            hindu_day=request.day
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calendar conversion failed: {str(e)}")


@router.post("/gregorian-to-hindu", response_model=GregorianToHinduResponse)
async def convert_gregorian_to_hindu(request: GregorianToHinduRequest):
    """Convert Gregorian calendar date to Hindu calendar."""
    try:
        date_obj = date.fromisoformat(request.date)
        hindu_date = CalendarConverter.gregorian_to_hindu(date_obj)
        return GregorianToHinduResponse(
            hindu_month=hindu_date["month"],
            hindu_day=hindu_date["day"],
            gregorian_date=request.date
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calendar conversion failed: {str(e)}")
