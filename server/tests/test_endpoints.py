import os
import sys
import time
import requests

BASE = os.environ.get('SERVER_BASE','http://localhost:5000')

def wait_for_server(timeout=15):
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(BASE + '/')
            # connection established (may be 404)
            return True
        except requests.exceptions.RequestException:
            time.sleep(0.5)
    return False

def test_forecast():
    url = BASE + '/api/forecast'
    payload = {'values':[100,110,120,130,140,150,160,170,180,190,200,210]}
    r = requests.post(url, json=payload, timeout=20)
    if r.status_code != 200:
        print('forecast failed:', r.status_code, r.text)
        return False
    j = r.json()
    ok = 'forecast' in j and isinstance(j['forecast'], list) and len(j['forecast'])>0
    if not ok:
        print('forecast response invalid:', j)
    else:
        print('forecast OK: returned', len(j['forecast']), 'steps')
    return ok

def test_route():
    url = BASE + '/api/route'
    payload = {'origin':'Seoul, Korea','destination':'Incheon, Korea'}
    r = requests.post(url, json=payload, timeout=30)
    if r.status_code != 200:
        print('route failed:', r.status_code, r.text)
        return False
    j = r.json()
    ok = ('km' in j and 'polyline' in j)
    if not ok:
        print('route response invalid:', j)
    else:
        print('route OK: km=', j.get('km'))
    return ok

def main():
    print('Waiting for server at', BASE)
    if not wait_for_server(20):
        print('Server not reachable at', BASE)
        sys.exit(2)
    ok1 = test_forecast()
    ok2 = test_route()
    if ok1 and ok2:
        print('ALL TESTS PASSED')
        sys.exit(0)
    else:
        print('SOME TESTS FAILED')
        sys.exit(3)

if __name__ == '__main__':
    main()
