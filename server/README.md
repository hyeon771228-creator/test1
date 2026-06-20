SARIMA Forecast Server

This small Flask server fits a SARIMA model and returns 24-step forecasts with 95% CI.

Setup (Windows PowerShell):

1. Create and activate virtualenv

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install requirements

```powershell
pip install -r requirements.txt
```

3. Run server

```powershell
python app.py
```

Usage

- POST multipart/form-data with key `file` (CSV) to `http://localhost:5000/api/forecast` or
- POST JSON `{ "values": [123, 234, ...] }` to the same endpoint.

Response JSON structure:

{
  "phi": ..., "theta": ..., "sphi": ..., "aic": ..., "forecast": [24 values], "lower": [24 values], "upper": [24 values]
}

Notes

- The server uses statsmodels SARIMAX(1,1,1)(1,1,1,S) where S defaults to 12 if enough data exists.
- For production use, run under a proper WSGI server and secure the endpoint.
Additional: Google Maps proxy endpoints

- Set environment variable `GOOGLE_MAPS_API_KEY` with a server-side Maps API key (enable Distance Matrix and Directions APIs).
- POST JSON `{ "origin": "Seoul, Korea", "destination": "Incheon, Korea" }` to `http://localhost:5000/api/route`.
- Response: `{ "km": 123, "meters": 123456, "polyline": "<encoded>", "start": {"lat": ..., "lng": ...}, "end": {...} }`.

This proxy allows the frontend to avoid exposing the Maps API key for distance/directions requests. The frontend still needs the Google Maps JavaScript library loaded to render maps and decode polylines (you can use a restricted client key or the same key if acceptable in your environment).

 Automated local tests
 ---------------------

 There is a simple test harness under `server/tests/test_endpoints.py` which performs two checks against a running local server:

 - POST `/api/forecast` with a sample time-series and verify a `forecast` array is returned.
 - POST `/api/route` with `origin`/`destination` and verify `km` and `polyline` are returned.

 To run the tests automatically (starts server, runs tests, stops server), use the helper PowerShell script `server/run_tests.ps1` from the repository root. Example (PowerShell):

 ```powershell
 # Ensure venv activated or python available
 # python -m venv .venv
 # .\.venv\Scripts\Activate.ps1
 pip install -r server\requirements.txt

 # Set server-side Google Maps key for route tests (required)
 $env:GOOGLE_MAPS_API_KEY = 'YOUR_SERVER_GOOGLE_MAPS_KEY'

 # Run automated test runner (starts server, runs tests, stops server)
 .\server\run_tests.ps1
 ```

 The test script will exit with code 0 on success. If `/api/route` fails due to missing or invalid `GOOGLE_MAPS_API_KEY`, the test will report the failure and non-zero exit code.
