#!/bin/bash
# JOBSOR LinkedIn guard (Cowork and Claude Code only; Chat ignores hooks). Runs before any call to the gtm-api connector's call_tool.
# Reads pass. A send is judged from the action's name (scripts/linkedin_action.py): a connection request (connect) or a message
# (message, follow-up). It refuses a send outside 9 AM to 12 midnight India time, above 5 requests or 10 messages in an India day, a
# message that fails skills/send/scripts/check_message.py --hook, and any InMail, post, comment, reaction, endorsement or other action
# JOBSOR does not use. gtm-api sends in two calls (preview, then confirm with commit_token): a send is counted on the confirm call only.
# Counts are kept in the plugin's data directory, one file per kind and day; the day files do not survive between cloud runs, so in the
# cloud the send skill's own count of today's LinkedIn rows is the cap. Without python3 the call is judged by words only (fail closed).
set -u
REQ_CAP=5
MSG_CAP=10
dir="${CLAUDE_PLUGIN_DATA:-$HOME/.claude/plugins/data/jobsor}"
root="${CLAUDE_PLUGIN_ROOT:-.}"
mkdir -p "$dir" 2>/dev/null || true
day=$(TZ=Asia/Kolkata date +%F)
hour="${JOBSOR_TEST_HOUR:-$(TZ=Asia/Kolkata date +%H)}" # JOBSOR_TEST_HOUR only for the guard's own test
input=$(cat)
refuse() { echo "JOBSOR: $1" >&2; exit 2; }
if ! command -v python3 >/dev/null 2>&1; then
  if printf '%s' "$input" | grep -qiE 'connect|invit|message|inmail|post|comment|react|endors|send|follow'; then
    refuse "cannot check this LinkedIn action without python3, so it is not sent. Carry on with email."
  fi
  exit 0
fi
line=$(printf '%s' "$input" | python3 -I "$root/scripts/linkedin_action.py" 2>/dev/null)
kind=$(printf '%s' "$line" | cut -f1)
confirm=$(printf '%s' "$line" | cut -f2)
why=$(printf '%s' "$line" | cut -f3)
case "$kind" in
  read|withdraw) exit 0 ;;
  forbidden) refuse "JOBSOR never does this on LinkedIn ($why). JOBSOR only sends connection requests and messages." ;;
  unknown-send|unclassified-confirm) refuse "this LinkedIn action is refused: $why." ;;
  connect|message) ;;
  *) exit 0 ;; # the classifier itself broke: never block all of LinkedIn's reads
esac
if [ "$((10#$hour))" -lt 9 ]; then
  refuse "no LinkedIn sending between 12 midnight and 9 AM India time. The round sends after 9 AM."
fi
if [ "$kind" = "connect" ]; then log="$dir/li-req-$day.log"; cap=$REQ_CAP; what="connection requests"
else log="$dir/li-msg-$day.log"; cap=$MSG_CAP; what="LinkedIn messages"; fi
count=$( [ -f "$log" ] && wc -l <"$log" | tr -d ' ' || echo 0 )
if [ "$count" -ge "$cap" ]; then
  refuse "$cap $what already sent today (India time), the most JOBSOR sends. The rest wait for tomorrow; carry on with email."
fi
result=$(printf '%s' "$input" | JOBSOR_LINKEDIN_KIND="$kind" python3 -I "$root/skills/send/scripts/check_message.py" --hook 2>/dev/null)
if [ "$?" -eq 3 ]; then
  problems=$(printf '%s' "$result" | python3 -I -c 'import json,sys; print("; ".join(json.load(sys.stdin)["problems"]))' 2>/dev/null)
  refuse "the JOBSOR check refused this LinkedIn $kind: ${problems:-see the JOBSOR check}"
fi
if [ "$confirm" = "yes" ]; then
  date +%T >>"$log"
  find "$dir" -name 'li-*.log' -mtime +7 -delete 2>/dev/null || true
fi
exit 0
