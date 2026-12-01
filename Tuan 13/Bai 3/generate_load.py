"""Generate local traffic for RED dashboard and Prometheus alert evidence."""
import argparse
import json
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['success', 'failure'])
    parser.add_argument('--seconds', type=int, default=None)
    parser.add_argument('--rps', type=float, default=3)
    args = parser.parse_args()
    if args.rps <= 0:
        parser.error('--rps must be positive')
    seconds = args.seconds if args.seconds is not None else (15 if args.mode == 'success' else 135)
    if seconds <= 0:
        parser.error('--seconds must be positive')

    payload = {'account_id': 'demo' if args.mode == 'success' else 'fail'}
    request = Request('http://127.0.0.1:8000/orders', data=json.dumps(payload).encode(),
                      headers={'Content-Type': 'application/json'})
    deadline = time.monotonic() + seconds
    next_request = time.monotonic()
    counts = {}
    while time.monotonic() < deadline:
        try:
            with urlopen(request, timeout=5) as response:
                status = response.status
        except HTTPError as error:
            status = error.code
        counts[status] = counts.get(status, 0) + 1
        next_request += 1 / args.rps
        time.sleep(max(0, next_request - time.monotonic()))
    print(f'{args.mode}: {counts}')
    if args.mode == 'failure' and 503 not in counts:
        raise SystemExit('No 503 responses. Check DEMO_FAILURE=1 in Compose.')


if __name__ == '__main__':
    main()
