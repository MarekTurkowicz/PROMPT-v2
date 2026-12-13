#!/usr/bin/env bash
# Pobiera listę zadań organizacji (GET /api/task/organizations/<id>/tasks/).
# Logowanie: login.sh (DJANGO_SUPERUSER_EMAIL, DJANGO_SUPERUSER_PASSWORD, BASE, ENV_FILE).
#
# Wymagane:
#
# Opcjonalne:
#   ORG_ID       id organizacji z odpowiedzi create-organization.sh (domyślnie 1)
#   LIMIT        rozmiar strony     (domyślnie 50)
#   OFFSET       przesunięcie       (domyślnie 0)
#   PROJECT_ID   filtr projektu     (domyślnie brak)
#   OVERDUE      filtr zaległych    (domyślnie brak; true albo false)
#
# Przykład:
#   ORG_ID=1 LIMIT=20 OVERDUE=true ./get-tasks-list.sh

set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# shellcheck disable=SC1091
source "$SCRIPT_DIR/login.sh"
api_session

#: "${ORG_ID:?Ustaw ORG_ID (id z odpowiedzi create-organization.sh)}"

LIMIT="${LIMIT:-50}"
OFFSET="${OFFSET:-0}"
ORG_ID="${ORG_ID:-1}"

QUERY="limit=${LIMIT}&offset=${OFFSET}"
if [[ -n "${PROJECT_ID:-}" ]]; then
  QUERY+="&project_id=${PROJECT_ID}"
fi
if [[ -n "${OVERDUE:-}" ]]; then
  QUERY+="&overdue=${OVERDUE}"
fi

api_request "$BASE/api/task/organizations/${ORG_ID}/tasks/?${QUERY}"
echo
