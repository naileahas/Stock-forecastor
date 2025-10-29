from app.services.calculations import run_simulation
import numpy as np

if __name__ == "__main__":
    np.random.seed(42)
    for horizon_days in ["1M"]:
        try:
            r = run_simulation(
                symbol="AAPL",
                simulations=1000,      
                horizon_days=horizon_days,
                mode="historical"
            )
            print("OK:", r["steps"], r["S0"])
        except Exception as e:
            print(f"{horizon_days}: ERROR → {e}")
