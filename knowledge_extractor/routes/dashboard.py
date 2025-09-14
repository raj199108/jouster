import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from configuration.config import logger
from views.dashboard_views import DashboardViews
from models.dashboard_models import (
    SearchInputResponse,
    AnalyzeInputResponse,
    SearchInputRequest,
    AnalyzeInputRequest,
)

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
    responses={404: {"description": "Not found"}},
)

view_obj = DashboardViews()


@router.get("/search", response_model=SearchInputResponse, status_code=200)
async def search_input(topic: Optional[str] = None, keyword: Optional[str] = None) -> SearchInputResponse:
    try:
        response = await view_obj.search_input(topic, keyword)  
        return response
    except Exception as e:
        return JSONResponse(status_code=500, content={"data": {}, "error": True, "message": str(e)})

    
@router.get("/all", response_model=SearchInputResponse, status_code=200)
async def get_all_analyses(limit: int = 50, offset: int = 0) -> SearchInputResponse:
    try:
        response = await view_obj.get_all_analyses(limit, offset)
        return response
    except Exception as e:
        return JSONResponse(status_code=500, content={"data": {}, "error": True, "message": str(e)})


@router.post("/analyze", response_model=AnalyzeInputResponse)
async def analyze_input(request: AnalyzeInputRequest) -> AnalyzeInputResponse:
    try:
        # Extract provider and model from the request
        provider = request.provider.value if request.provider else "openai"
        model = request.get_model()
        
        logger.info(f"Analyze request: {len(request.text)} texts, provider={provider}, model={model}")
        response = await view_obj.analyze_input(request, provider, model)
        return response
    except Exception as e:
        logger.error(f"Analyze endpoint error: {str(e)}")
        return JSONResponse(status_code=500, content={"data": {}, "error": True, "message": str(e)})
