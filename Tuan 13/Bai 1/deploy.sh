#!/usr/bin/env bash
set -euo pipefail

SHA="${1:?Usage: deploy.sh <40-character git SHA> <owner/repo>}"
[[ "$SHA" =~ ^[0-9a-f]{40}$ ]] || { echo 'Invalid git SHA' >&2; exit 2; }
REPOSITORY="${2:?Pass owner/repo}"
REPOSITORY="${REPOSITORY,,}"
[[ "$REPOSITORY" =~ ^[a-z0-9_.-]+/[a-z0-9_.-]+$ ]] || { echo 'Invalid repository' >&2; exit 2; }
IMAGE="ghcr.io/$REPOSITORY:$SHA"
CURRENT="$(docker container inspect -f '{{.Config.Image}}' soa-b10-api 2>/dev/null || true)"
docker pull "$IMAGE"
docker rm -f soa-b10-candidate >/dev/null 2>&1 || true
docker run -d --name soa-b10-candidate -p 127.0.0.1:18000:8000 "$IMAGE" >/dev/null
cleanup() { docker rm -f soa-b10-candidate >/dev/null 2>&1 || true; }
trap cleanup EXIT
for attempt in {1..20}; do
  if curl --fail --silent http://127.0.0.1:18000/readyz >/dev/null; then break; fi
  [[ "$attempt" -eq 20 ]] && { echo 'Candidate failed readiness' >&2; exit 1; }
  sleep 2
done
# Brief cutover downtime on one VM; keep the previous immutable image for rollback.
docker rm -f soa-b10-api >/dev/null 2>&1 || true
docker run -d --restart unless-stopped --name soa-b10-api -p 127.0.0.1:8000:8000 "$IMAGE" >/dev/null
for attempt in {1..20}; do
  if curl --fail --silent http://127.0.0.1:8000/healthz >/dev/null; then
    printf '%s\n' "$IMAGE" > /opt/api/current-image
    echo "Deployed $IMAGE; previous: $CURRENT"
    exit 0
  fi
  sleep 2
done
docker rm -f soa-b10-api >/dev/null 2>&1 || true
if [[ -n "$CURRENT" ]]; then
  docker run -d --restart unless-stopped --name soa-b10-api -p 127.0.0.1:8000:8000 "$CURRENT" >/dev/null
  echo "Smoke test failed; restored $CURRENT" >&2
else
  echo 'Smoke test failed; no previous image to restore' >&2
fi
exit 1
