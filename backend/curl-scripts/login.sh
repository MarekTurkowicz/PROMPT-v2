# Sesja CSRF do lokalnego API. Dołączaj przez source, nie uruchamiaj osobno.
#
#   source "$SCRIPT_DIR/login.sh"
#   api_session
#
# Wymagane (otoczenie albo ENV_FILE, domyślnie .env w katalogu głównym repozytorium):
#   DJANGO_SUPERUSER_EMAIL
#   DJANGO_SUPERUSER_PASSWORD
# Zmienne już ustawione w shellu mają pierwszeństwo.
#
# Opcjonalne:
#   BASE       adres API          (domyślnie http://localhost:8000)
#   ENV_FILE   plik ze zmiennymi  (domyślnie ../../.env względem tego pliku)
#
# Po api_session dostępne są BASE, JAR oraz funkcje csrf i api_request.
# Plik ciasteczek jest usuwany przy wyjściu ze skryptu.

_CURL_SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

_load_env_file() {
  local file="$1" line key value
  [[ -f "$file" ]] || return 0
  while IFS= read -r line || [[ -n "$line" ]]; do
    [[ "$line" =~ ^[[:space:]]*# ]] && continue
    [[ "$line" =~ ^[[:space:]]*$ ]] && continue
    [[ "$line" != *=* ]] && continue
    key=${line%%=*}
    value=${line#*=}
    key=${key#"${key%%[![:space:]]*}"}
    key=${key%"${key##*[![:space:]]}"}
    key=${key#export }
    [[ -n "${!key+x}" ]] && continue
    if [[ ${#value} -ge 2 && ( "$value" == \"*\" || "$value" == \'*\' ) ]]; then
      value=${value:1:${#value}-2}
    fi
    export "$key=$value"
  done < "$file"
}

csrf() { awk '$6 == "csrftoken" { print $7 }' "$JAR"; }

api_request() {
  curl -sS -f -b "$JAR" -c "$JAR" \
    -H "X-CSRFToken: $(csrf)" \
    -H "Referer: $BASE/" \
    "$@"
}

api_session() {
  ENV_FILE="${ENV_FILE:-$_CURL_SCRIPT_DIR/../../.env}"
  _load_env_file "$ENV_FILE"

  : "${DJANGO_SUPERUSER_EMAIL:?Ustaw DJANGO_SUPERUSER_EMAIL (albo dodaj ją do $ENV_FILE)}"
  : "${DJANGO_SUPERUSER_PASSWORD:?Ustaw DJANGO_SUPERUSER_PASSWORD (albo dodaj ją do $ENV_FILE)}"

  BASE="${BASE:-http://localhost:8000}"
  JAR=$(mktemp)
  trap 'rm -f "$JAR"' EXIT

  curl -sS -c "$JAR" -o /dev/null "$BASE/api/access/csrf/"

  local login_json
  login_json=$(
    DJANGO_SUPERUSER_EMAIL="$DJANGO_SUPERUSER_EMAIL" \
    DJANGO_SUPERUSER_PASSWORD="$DJANGO_SUPERUSER_PASSWORD" \
    python3 -c 'import json, os; print(json.dumps({"email": os.environ["DJANGO_SUPERUSER_EMAIL"], "password": os.environ["DJANGO_SUPERUSER_PASSWORD"]}))'
  )

  api_request \
    -H "Content-Type: application/json" \
    -d "$login_json" \
    "$BASE/api/access/login/" >/dev/null
}
