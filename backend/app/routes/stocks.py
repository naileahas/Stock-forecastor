from fastapi import APIRouter, HTTPException, Query
from app.services.market_data import MarketDataService 

router = APIRouter(
    prefix="/stocks"
)

@router.get("/{symbol}")
def get_stock_data(symbol: str,
    horizon_days: str = Query(..., description="Example: 1M, 3M, 6M, 1Y, 5Y"),
):
    service = MarketDataService()
    try:
        data_fetch = service.get_stock_data(symbol, horizon_days)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not data_fetch:
        raise HTTPException(status_code=404, detail="symbol not found")
    
    return data_fetch
    
    
    