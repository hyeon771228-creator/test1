from flask import Flask, request, jsonify
from flask_cors import CORS
import io
import pandas as pd
import numpy as np
from statsmodels.tsa.statespace.sarimax import SARIMAX
import os
import requests

app = Flask(__name__)
CORS(app)

@app.route('/api/forecast', methods=['POST'])
def forecast():
    # Accept CSV file upload (multipart/form-data) or JSON {values:[...]}
    try:
        values = None
        if 'file' in request.files:
            f = request.files['file']
            text = f.read().decode('utf-8')
            # try to parse CSV with pandas
            df = pd.read_csv(io.StringIO(text), header=None)
            # flatten to 1d numeric
            arr = df.values.flatten()
            nums = [float(x) for x in arr if _is_number(x)]
            values = nums
        else:
            data = request.get_json(force=True)
            if data and 'values' in data:
                values = [float(x) for x in data['values']]
        if not values or len(values) < 6:
            return jsonify({'error':'Need at least 6 monthly values under "values" or upload CSV file.'}), 400
        # fit SARIMA(1,1,1)(1,1,1,12)
        endog = pd.Series(values)
        # If less than seasonal period, reduce seasonal order
        seasonal = 12 if len(endog) >= 24 else max(1, int(len(endog)/2))
        model = SARIMAX(endog, order=(1,1,1), seasonal_order=(1,1,1,seasonal), enforce_stationarity=False, enforce_invertibility=False)
        res = model.fit(disp=False)
        forecast_steps = 24
        fcast = res.get_forecast(steps=forecast_steps)
        mean = fcast.predicted_mean.round().astype(int).tolist()
        conf = fcast.conf_int(alpha=0.05)
        lower = conf.iloc[:,0].round().astype(int).tolist()
        upper = conf.iloc[:,1].round().astype(int).tolist()
        out = {
            'phi': float(getattr(res.params, 'ar.L1', np.nan)) if 'ar.L1' in res.params.index else None,
            'theta': float(getattr(res.params, 'ma.L1', np.nan)) if 'ma.L1' in res.params.index else None,
            'sphi': float(res.params[[p for p in res.params.index if 'ar.S' in p][0]]) if any('ar.S' in p for p in res.params.index) else None,
            'aic': float(res.aic),
            'forecast': mean,
            'lower': lower,
            'upper': upper
        }
        return jsonify(out)
    except Exception as e:
        return jsonify({'error':str(e)}), 500


def _is_number(x):
    try:
        float(x)
        return True
    except:
        return False


@app.route('/api/route', methods=['POST'])
def route_proxy():
    # Proxy endpoint: accepts JSON {origin: str, destination: str}
    # Returns {km:int, polyline: str, start:{lat,lng}, end:{lat,lng}}
    key = os.environ.get('GOOGLE_MAPS_API_KEY')
    if not key:
        return jsonify({'error':'Server missing GOOGLE_MAPS_API_KEY env var'}), 500
    try:
        data = request.get_json(force=True)
        origin = data.get('origin')
        destination = data.get('destination')
        if not origin or not destination:
            return jsonify({'error':'origin and destination required'}), 400
        # Distance Matrix
        dm_url = 'https://maps.googleapis.com/maps/api/distancematrix/json'
        dm_resp = requests.get(dm_url, params={'units':'metric','origins':origin,'destinations':destination,'key':key}, timeout=15)
        dmj = dm_resp.json()
        if dmj.get('status') != 'OK':
            return jsonify({'error':'DistanceMatrix error','detail':dmj}), 500
        elem = dmj['rows'][0]['elements'][0]
        if elem.get('status') != 'OK':
            return jsonify({'error':'DistanceMatrix element error','detail':elem}), 500
        meters = elem['distance']['value']
        km = max(1, int(round(meters/1000.0)))
        # Directions for polyline and leg endpoints
        dr_url = 'https://maps.googleapis.com/maps/api/directions/json'
        dr_resp = requests.get(dr_url, params={'origin':origin,'destination':destination,'key':key}, timeout=15)
        drj = dr_resp.json()
        if drj.get('status') != 'OK' or not drj.get('routes'):
            return jsonify({'error':'Directions error','detail':drj}), 500
        route0 = drj['routes'][0]
        poly = route0.get('overview_polyline',{}).get('points')
        leg = route0.get('legs',[{}])[0]
        start = leg.get('start_location') or {}
        end = leg.get('end_location') or {}
        return jsonify({'km':km,'meters':meters,'polyline':poly,'start':start,'end':end})
    except Exception as e:
        return jsonify({'error':str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
