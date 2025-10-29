# STOCK FORECASTER
#### Video Demo: [https://youtu.be/V_5uIR6YBho]
#### Description:
Stock Forecaster is a full-stack web application that uses Monte Carlo Simulation and a Geometric Brownian Motion model to calculate future stock prices. 

## How it works 
Users input any stock ticker, number of simulations, time horizon, and mode according to their needs. The website itself contains descriptions of what each variable impacts and how to alter it in accordance with the desired simulation, where the number of simulations dictates the prospective outcomes, the time horizon is the span of the paths, and the mode impacts how the drift is calculated, which dictates the functionality of the simulation. The risk-neutral mode uses the risk-free rate as a drift (which I used the U.S. Treasury yield), which is more appropriate for options pricing and risk management. In contrast, the historical mode calculates the drift based on log changes in price, which is better suited for investment decisions. 

## Project structure 
project/
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── api/
│   │   │   │   └── simulate/
│   │   │   │       └── route.ts
│   │   │   ├── page.tsx
│   │   │   └── globals.css
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   │   ├── portfolio.py
│   │   │   └── stocks.py
│   │   ├── services/
│   │   │   ├── calculations.py
│   │   │   └── market_data.py
│   │   └── models/
│   │       └── schemas.py
│   ├── main.py
│   └── requirements.txt
│   └── .env
└── README.md

## Backend files  
**`Main.py`**
This file contains the FastAPI initialisation and CORS middleware to allow communication between the backend and Next.js frontend. It also includes the routers and environment files to access API’s through encrypted keys. 

**Routes: `stock.py` ** & ** `portfolio.py`**
The API routes are organised into two files, `stock.py` and `portfolio.py`. `stocks.py` handles data fetching using the GET method, whilst `portfolio.py` was used for computing operations using POST request to run the simulations. In terms of the frontend only `portfolio.py` is used however this seperation was vital during my testing as it allowed me to see if my fetching service was successful.

**`market_data.py`** 
This file is used for 2 functions, fetching stock data and fetching yield data. The `get_stock_data()` service uses the user input to fetch real time and historical market data on the stock using the Yahoo Finance public API (yFinance) and uses a caching mechanism to avoid API calls within the hour as it would be unnecessary and only impair performance. The `get_yield_data()` service is used to fetch U.S treasury yields which will then be used for risk-neutral mode, it fetches the data from the Federal Reserve Economic Data (FRED) API according to the horizon days inputted.

**`calculations.py`** 
This file contains all calculations needed for the monte carlo simulation. `get_closing_data()` imports the data fetched by the `market_data.py` file into this file which will then be used for calculations. `drift_rate()` calculates drift based on the mode chosen, if historic it will take the data fetched and calculate the log change in price, which mean will then be taken as the drift. Whilst risk-neutral mode will just use the U.S treasury yield fetched. Then `vol_drift()` uses the same logic for drift but adds the calculations for volatility using standard deviation. `generate_chart()` is then used to create the graph itself using Matplotlib to visualize the data. Plotting a maximum of 100 simulated paths as well as the best, worst, and median case scenarios in different colors. lastly `run_simulation()` is then used to combine all of the data calculated and fetch to simulate the stock forecaster, returning essential variables and the image itself.

## Frontend files  ##
**`src/app/globals.css`**
This is where most if not all the styling is done for the web-app, defines classes like `.header`, `.section1`, `.desc` and others using CSS to simplify page styling.

**`src/app/page.tsx`**
Main component rendering the whole web-application using REACT, uses a `handleSimulate` function to send the POST request into the backend using the next.js API route. Includes a loading, error, and results extension.

**`src/app/api/route.ts`**
This file works as a middleman between the frontend and backend, seperated for privacy and functionality, it takes POST requests from frontend and sends them to the fastAPI server through the local url.

## Challenges and design choices ##
Learning all of these new technologies was difficult in and of itself, there was a lot of documentation to read and testing to do though it seemed simple in my head as a concept. There were also many design choices that extended the length of this project due to my desire to be as technical and ambitous as possible, firstly giving the user a choice between different modes. I knew it would make my website more versatile but also require me to find and use another API, in the end I chose to be intricate. Additionally, there was a choice of making the graphs from REACT or matplotlib, I knew I could make the graphs interactable if I used REACT however that would require tons more documentation and extend the duration of my project even more, so I decided to stick with a static matplotlib picture instead as I had already extended my abilities. 