#!/bin/bash
# JOBSOR LinkedIn guard (Cowork and Claude Code only; Chat ignores hooks). Runs before any connector's call_tool; calls that are not
# LinkedIn (no "gtm" in the tool's name, no "linkedin" in the call, no commit_token) are left alone.
# Reads pass. A send is judged from the action's name and fields (scripts/linkedin_action.py): a connection request (connect) or a
# message (message, follow-up). It refuses a send outside 9 AM to 12 midnight India time, above 5 requests or 10 messages in an India
# day, a message that fails skills/send/scripts/check_message.py --hook, more than one recipient, and any InMail, bulk, group or event
# action, post, comment, reaction, endorsement or other action JOBSOR does not use. gtm-api sends in two calls (preview, then confirm
# with commit_token): a send is counted on the confirm call only.
# Counts are kept in the plugin's data directory, one file per kind and day; the day files do not survive between cloud runs, so in the
# cloud the send skill's own count of today's LinkedIn rows is the cap.
# When a check cannot run, only a clearly read-only action passes.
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
# The folders in the hook's JSON say nothing about the call.
call=$(printf '%s' "$input" | sed -E 's/"(transcript_path|cwd)" *: *"[^"]*"//g' 2>/dev/null) || call=$input
printf '%s' "$call" | grep -qiE '"tool_name" *: *"[^"]*gtm|linkedin|commit_token' || exit 0

# True only when every action name in the call starts like a read and there is nothing to confirm.
read_only() {
  printf '%s' "$call" | grep -q 'commit_token' && return 1
  names=$(printf '%s' "$call" | grep -oE '"(name|tool|tool_name|toolName|action|actionName|action_name)" *: *"[A-Za-z0-9_.:/-]+"' \
    | sed 's/^[^:]*: *"//; s/"$//' | grep -v '^mcp__')
  [ -n "$names" ] || return 1
  printf '%s\n' "$names" | grep -qiE 'send|invit|connect_|_connect$|inmail|create|publish|reply|respond|react|endors|comment_on' && return 1
  ! printf '%s\n' "$names" | sed 's/.*[.:/]//' | grep -qvE '^(get|list|search|find|read|fetch|view|show|check|lookup|count|status|describe|retrieve|query)([_A-Z-]|$)'
}
cannot() { read_only && exit 0; refuse "cannot check this LinkedIn action, so it is not sent. Carry on with email."; }

command -v python3 >/dev/null 2>&1 || cannot
line=$(printf '%s' "$input" | python3 -I "$root/scripts/linkedin_action.py" 2>/dev/null) || cannot
kind=$(printf '%s' "$line" | cut -f1)
confirm=$(printf '%s' "$line" | cut -f2)
why=$(printf '%s' "$line" | cut -f3)
case "$kind" in
  read|withdraw) exit 0 ;;
  forbidden) refuse "JOBSOR never does this on LinkedIn ($why). JOBSOR only sends connection requests and messages." ;;
  unknown-send|unclassified-confirm) refuse "this LinkedIn action is refused: $why." ;;
  connect|message) ;;
  *) cannot ;;
esac
if [ "$((10#$hour))" -lt 9 ]; then
  refuse "no LinkedIn sending between 12 midnight and 9 AM India time. The round sends after 9 AM."
fi
if [ "$kind" = "connect" ]; then log="$dir/li-req-$day.log"; cap=$REQ_CAP; what="connection requests"
else log="$dir/li-msg-$day.log"; cap=$MSG_CAP; what="LinkedIn messages"; fi
full="$cap $what already sent today (India time), the most JOBSOR sends. The rest wait for tomorrow; carry on with email."
count() { python3 -I "$root/skills/round/scripts/jobsor.py" count --log "$log" --cap "$cap" "$@" >/dev/null 2>&1; }
broken="the JOBSOR check could not run, so this LinkedIn $kind is not sent. Carry on with email."
count; code=$?
[ "$code" -eq 3 ] && refuse "$full"
[ "$code" -eq 0 ] || refuse "$broken"
# Every message text in the call is checked, whatever its field is called.
texts=$(printf '%s' "$input" | python3 -I "$root/scripts/linkedin_action.py" --texts 2>/dev/null) || refuse "$broken"
while IFS= read -r one; do
  result=$(printf '%s' "$one" | JOBSOR_LINKEDIN_KIND="$kind" python3 -I "$root/skills/send/scripts/check_message.py" --hook 2>/dev/null)
  code=$?
  if [ "$code" -eq 3 ]; then
    problems=$(printf '%s' "$result" | python3 -I -c 'import json,sys; print("; ".join(json.load(sys.stdin)["problems"]))' 2>/dev/null)
    refuse "the JOBSOR check refused this LinkedIn $kind: ${problems:-see the JOBSOR check}"
  fi
  [ "$code" -eq 0 ] || refuse "$broken"
done <<<"$texts"
if [ "$confirm" = "yes" ]; then
  count --add; code=$? # checked again and added under one lock
  [ "$code" -eq 3 ] && refuse "$full"
  [ "$code" -eq 0 ] || refuse "$broken"
  find "$dir" -name 'li-*.log' -mtime +7 -delete 2>/dev/null || true
fi
exit 0
