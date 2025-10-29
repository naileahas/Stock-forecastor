from pydantic import BaseModel, Field

class SimulationRequest(BaseModel):
    symbol: str 
    simulations: int
    horizon_days: str
    mode: str