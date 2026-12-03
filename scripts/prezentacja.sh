#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."

compose=(docker compose -f compose.yaml)
case "${1:-}" in
    '') ;;
    --cloud)
        if [[ -f .env ]]; then compose+=(--env-file .env); fi
        compose+=(--env-file .env.cloud -f compose.cloud.yaml)
        ;;
    *) echo 'Użycie: Prezentacja.cmd [--cloud]' >&2; exit 2 ;;
esac
compose+=(--profile analiza)

echo 'Uruchamiam pogodynkę, inteligentny pokój i analizę PM2.5.'
"${compose[@]}" up -d --build
echo 'Czekam na wykonanie notebooka i zapis nowego raportu.'
if ! "${compose[@]}" wait analiza; then
    "${compose[@]}" logs --tail 20 analiza >&2
    exit 1
fi
analysis_id=$("${compose[@]}" ps -a -q analiza)
if [[ $(docker inspect --format '{{.State.ExitCode}}' "$analysis_id") != 0 ]]; then
    "${compose[@]}" logs --tail 20 analiza >&2
    exit 1
fi

binding=$("${compose[@]}" port dashboard 80)
url="http://localhost:${binding##*:}"
ready() {
    curl -fs --max-time 4 "$url/api/state" |
        python3 -c 'import json, sys; s=json.load(sys.stdin); sys.exit(not (s.get("ready") and (s.get("outdoor") or {}).get("active_devices") == 3))' 2>/dev/null &&
    curl -fs --max-time 4 "$url/grafana/api/dashboards/uid/fiphwsj" -o /dev/null &&
    curl -fsI --max-time 4 "$url/analiza/" -o /dev/null
}
deadline=$((SECONDS + 120))
until ready; do
    if (( SECONDS >= deadline )); then
        echo "Pokaz nie jest jeszcze gotowy. Sprawdź stan usług i adres $url." >&2
        "${compose[@]}" ps -a >&2
        exit 1
    fi
    sleep 2
done

echo "Pokaz gotowy: $url/"
if command -v cmd.exe >/dev/null; then
    cmd.exe /d /c start "" "$url/" </dev/null || echo "Otwórz $url/ w przeglądarce."
fi
echo 'Naciśnij Enter po prezentacji, aby zatrzymać laboratorium.'
if IFS= read -r; then
    "${compose[@]}" stop
fi
