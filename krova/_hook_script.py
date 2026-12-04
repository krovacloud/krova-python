"""The shell the Cube runs to deliver a process's exit webhook.

It is plain POSIX ``sh`` plus ``sha256sum``, ``od``, ``date`` and ``stat`` (coreutils), and one of
``curl``, ``wget`` or ``python3`` to send the request. Nothing here is installed on the Cube.

The signature is the one Krova's own webhooks carry and ``@krova/webhook`` verifies (see
``packages/webhook/src/verify.ts`` in krova-node): the header ``X-Krova-Signature: t=<unix
seconds>,v1=<hex>``, where ``v1`` is the lowercase hex of ``HMAC_SHA256(secret, "<t>." + body)``,
with the other two headers ``X-Krova-Event`` and ``X-Krova-Delivery``. HMAC is built by hand from
``sha256sum`` so the secret is read from its file and never appears in a command line or in ``ps``.
"""

from __future__ import annotations

# ``hmac_hex KEYFILE MSGFILE`` prints the lowercase hex HMAC-SHA256 of MSGFILE, keyed with the
# bytes of KEYFILE. RFC 2104: a key over 64 bytes is hashed first, then padded with zeros to 64.
HMAC_FUNC = r"""
hex_to_esc() {
  rest=$1
  esc=
  while [ -n "$rest" ]; do
    pair=${rest%"${rest#??}"}
    rest=${rest#??}
    esc="$esc$(printf '\\%03o' "0x$pair")"
  done
  printf '%s' "$esc"
}
hmac_hex() {
  set -- "$1" "$2" $(od -An -v -tu1 < "$1")
  keyfile=$1
  msg=$2
  shift 2
  if [ "$#" -gt 64 ]; then
    kesc=
    for b in "$@"; do kesc="$kesc$(printf '\\%03o' "$b")"; done
    khex=$(printf "$kesc" | sha256sum | cut -d' ' -f1)
    set --
    rest=$khex
    while [ -n "$rest" ]; do
      pair=${rest%"${rest#??}"}
      rest=${rest#??}
      set -- "$@" "$((0x$pair))"
    done
  fi
  ipad=
  opad=
  n=0
  while [ "$n" -lt 64 ]; do
    if [ "$#" -gt 0 ]; then b=$1; shift; else b=0; fi
    ipad="$ipad$(printf '\\%03o' "$((b ^ 54))")"
    opad="$opad$(printf '\\%03o' "$((b ^ 92))")"
    n=$((n + 1))
  done
  inner=$({ printf "$ipad"; cat "$msg"; } | sha256sum | cut -d' ' -f1)
  iesc=$(hex_to_esc "$inner")
  { printf "$opad"; printf "$iesc"; } | sha256sum | cut -d' ' -f1
}
"""

# Python 3 as the last way to send the request. Redirects are refused: a 3xx is an HTTPError.
_PY_POST = r"""
import sys
import urllib.error
import urllib.request

url, body_path, delivery, signature = sys.argv[1:5]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


with open(body_path, "rb") as handle:
    data = handle.read()
request = urllib.request.Request(url, data=data, method="POST")
request.add_header("Content-Type", "application/json")
request.add_header("X-Krova-Event", "process.exited")
request.add_header("X-Krova-Delivery", delivery)
request.add_header("User-Agent", "krova-process-hook")
if signature:
    request.add_header("X-Krova-Signature", signature)
try:
    print(urllib.request.build_opener(NoRedirect).open(request, timeout=10).status)
except urllib.error.HTTPError as error:
    print(error.code)
except Exception:
    print("-")
"""

# Arguments: the process directory, then the backoff in seconds between attempts ("1 5 25").
# Does nothing unless the directory has a hook.log (a hook was asked for) and a hook.url. Reads
# the exit code from ``exit`` and the signal from ``signal`` (written by ``kill`` before it
# signals), sends the body once and retries on anything but a 2xx, three attempts in all, and
# logs each attempt to hook.log as ``attempt=<n> tool=<tool> status=<code or -> at=<epoch>``,
# ending with ``gave_up at=<epoch>`` if none succeeded. A redirect is never followed.
HOOK_SENDER = (
    HMAC_FUNC
    + r"""
d=$1
backoff=$2
[ -f "$d/hook.log" ] || exit 0
[ -s "$d/hook.url" ] || exit 0
url=$(cat "$d/hook.url")
id=${d##*/}

json_str() { printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'; }
iso() { date -u -d "@$1" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null; }
quote_or_null() { if [ -n "$1" ]; then printf '"%s"' "$1"; else printf null; fi; }

code=
[ -f "$d/exit" ] && code=$(cat "$d/exit")
case "$code" in "" | *[!0-9]*) code=null ;; esac
signal=
[ -f "$d/signal" ] && signal=$(cat "$d/signal")
case "$signal" in *[!A-Z0-9]*) signal= ;; esac
name=
[ -f "$d/name" ] && name=$(cat "$d/name")
if [ -n "$name" ]; then namejson="\"$(json_str "$name")\""; else namejson=null; fi
host=$(cat /proc/sys/kernel/hostname 2>/dev/null || uname -n)
started=$(stat -c %Y "$d/pid" 2>/dev/null)
exited=$(stat -c %Y "$d/exit" 2>/dev/null)
startedjson=null
[ -n "$started" ] && startedjson=$(quote_or_null "$(iso "$started")")
exitedjson=null
[ -n "$exited" ] && exitedjson=$(quote_or_null "$(iso "$exited")")

body="$d/hook.body"
(
  umask 077
  printf '{"type":"process.exited","processId":"%s","name":%s,"exitCode":%s,"signal":%s' \
    "$id" "$namejson" "$code" "$(quote_or_null "$signal")" > "$body"
  printf ',"startedAt":%s,"exitedAt":%s,"cubeHostname":"%s"}' \
    "$startedjson" "$exitedjson" "$(json_str "$host")" >> "$body"
)

sig=
if [ -f "$d/hook" ]; then
  t=$(date +%s)
  ( umask 077; printf '%s.' "$t"; cat "$body" ) > "$d/hook.msg"
  sig="t=$t,v1=$(hmac_hex "$d/hook" "$d/hook.msg")"
fi

if command -v curl >/dev/null 2>&1; then tool=curl
elif command -v wget >/dev/null 2>&1; then tool=wget
elif command -v python3 >/dev/null 2>&1; then tool=python3
else tool=none
fi

post() {
  case "$tool" in
    curl)
      set -- -sS -o /dev/null -w '%{http_code}' --max-time 10 -X POST \
        -H 'Content-Type: application/json' -H 'X-Krova-Event: process.exited' \
        -H "X-Krova-Delivery: $id" -H 'User-Agent: krova-process-hook' --data-binary "@$body"
      [ -n "$sig" ] && set -- "$@" -H "X-Krova-Signature: $sig"
      curl "$@" "$url" 2>/dev/null
      ;;
    wget)
      set -- -nv -S -O /dev/null --max-redirect=0 --timeout=10 --tries=1 \
        --header='Content-Type: application/json' --header='X-Krova-Event: process.exited' \
        --header="X-Krova-Delivery: $id" --user-agent='krova-process-hook' --post-file="$body"
      [ -n "$sig" ] && set -- "$@" --header="X-Krova-Signature: $sig"
      wget "$@" "$url" 2>&1 | grep -o 'HTTP/[0-9.]* [0-9][0-9][0-9]' | tail -n 1 | cut -d' ' -f2
      ;;
    python3)
      python3 -c '"""
    + _PY_POST
    + r"""' "$url" "$body" "$id" "$sig" 2>/dev/null
      ;;
  esac
}

n=1
while :; do
  status=
  [ "$tool" = none ] || status=$(post)
  case "$status" in [1-5][0-9][0-9]) ;; *) status=- ;; esac
  now=$(date +%s)
  printf 'attempt=%s tool=%s status=%s at=%s\n' "$n" "$tool" "$status" "$now" >> "$d/hook.log"
  case "$status" in 2??) break ;; esac
  if [ "$n" -ge 3 ] || [ "$tool" = none ]; then
    printf 'gave_up at=%s\n' "$(date +%s)" >> "$d/hook.log"
    break
  fi
  pause=$(printf '%s' "$backoff" | cut -d' ' -f"$n")
  sleep "${pause:-1}"
  n=$((n + 1))
done
rm -f "$d/hook.body" "$d/hook.msg"
"""
)
