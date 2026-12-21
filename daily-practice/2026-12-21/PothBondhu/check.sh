#!/bin/sh
# Build, test and exercise the packaged application on an available local port.
set -eu
cd "$(dirname "$0")"
sh build.sh
log=$(mktemp)
java -jar PothBondhu.jar 0 > "$log" 2>&1 &
pid=$!
cleanup() {
  kill "$pid" 2>/dev/null || true
  wait "$pid" 2>/dev/null || true
  rm -f "$log"
}
trap cleanup EXIT
for attempt in 1 2 3 4 5; do
  url=$(sed -n 's/^Open //p' "$log")
  if [ -n "$url" ]; then break; fi
  sleep 1
done
if [ -z "$url" ]; then cat "$log"; exit 1; fi
curl -fsS "$url/" | grep -q 'PothBondhu'
curl -fsS "$url/app.js" | grep -q 'drawMap'
curl -fsS "$url/style.css" | grep -q '.map'
first_route() {
  curl -fsS "$url/routes?from=mirpur&to=nsu&$1" | head -n 1
}
test "$(first_route sort=time)" = "47,60,mirpur,ecb,kuril,nsu"
test "$(first_route sort=fare)" = "64,35,mirpur,banani,badda,nsu"
test "$(first_route closed=0)" = "54,45,mirpur,banani,kuril,nsu"
test "$(curl -sS -o /dev/null -w '%{http_code}' "$url/routes?from=unknown&to=nsu")" = 400
echo "Packaged app and routing API passed."
