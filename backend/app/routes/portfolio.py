from fastapi import APIRouter, HTTPException
from app.models.schemas import SimulationRequest
from app.services.calculations import run_simulation


router = APIRouter(
    prefix="/simulate"
)

@router.post("/")
def simulate(request: SimulationRequest):
    symbol = request.symbol.upper().strip()
    simulations = request.simulations
    horizon_days = request.horizon_days
    result = run_simulation(symbol, simulations, horizon_days)
    if result is None:
        raise HTTPException(status_code=404, detail="Invalid inputs")
    return result

