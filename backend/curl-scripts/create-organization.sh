#!/usr/bin/env bash
# Tworzy organizację (POST /api/organization/).
# Logowanie: login.sh (DJANGO_SUPERUSER_EMAIL, DJANGO_SUPERUSER_PASSWORD, BASE, ENV_FILE).
#
# Opcjonalne:
#   ORG_NAME       nazwa              (domyślnie Acme)
#   ORG_TIMEZONE   strefa czasowa     (domyślnie Europe/Warsaw; puste = pole pominięte)
#   ORG_CURRENCY   waluta             (domyślnie PLN; puste = pole pominięte)
#   ORG_TAX_ID     NIP                (domyślnie puste = pole pominięte)
#
# Przykład:
#   ORG_NAME="Acme Sp. z o.o." ORG_CURRENCY=EUR ./create-organization.sh

set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# shellcheck disable=SC1091
source "$SCRIPT_DIR/login.sh"
api_session

ORG_NAME="${ORG_NAME:-Acme}"
ORG_TIMEZONE="${ORG_TIMEZONE:-Europe/Warsaw}"
ORG_CURRENCY="${ORG_CURRENCY:-PLN}"
ORG_TAX_ID="${ORG_TAX_ID:-}"

ORG_BODY=$(
  ORG_NAME="$ORG_NAME" \
  ORG_TIMEZONE="$ORG_TIMEZONE" \
  ORG_CURRENCY="$ORG_CURRENCY" \
  ORG_TAX_ID="$ORG_TAX_ID" \
  python3 -c '
import json, os
body = {"name": os.environ["ORG_NAME"]}
for key, env in (("timezone", "ORG_TIMEZONE"), ("currency", "ORG_CURRENCY"), ("tax_id", "ORG_TAX_ID")):
    value = os.environ.get(env, "").strip()
    if value:
        body[key] = value
print(json.dumps(body))
'
)

api_request \
  -H "Content-Type: application/json" \
  -d "$ORG_BODY" \
  "$BASE/api/organization/"
echo
