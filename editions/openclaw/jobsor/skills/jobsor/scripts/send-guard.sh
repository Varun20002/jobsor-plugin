#!/bin/bash
# JOBSOR send guard (Cowork and Claude Code only; Chat ignores hooks). Runs before any Gmail send, reply or forward tool call.
# The rules are in skills/round/scripts/jobsor.py (send-guard): 9 AM to 12 midnight India time, 100 a day, the message check
# (skills/send/scripts/check_message.py), and for a JOBSOR email one recipient with a fresh, unused permission from can-send.
# Mail the user sends in a session without JOBSOR needs no permission; other apps (Slack and others) are never touched.
# When the check cannot run (no python3, broken file), a JOBSOR email is refused and stays a draft; other mail passes (grep only).
# Counts are kept in the plugin's data directory, one file per day. The day count file does not survive between cloud runs, so in the
# cloud the send skill's own count of today's Sent rows is the cap.
set -u
CAP=100
dir="${CLAUDE_PLUGIN_DATA:-$HOME/.claude/plugins/data/jobsor}"
export CLAUDE_PLUGIN_DATA="$dir"
mkdir -p "$dir" 2>/dev/null || true
input=$(cat)
refuse() { echo "JOBSOR: $1" >&2; exit 2; }
# Old day files are removed after 7 days.
find "$dir" -name 'sends-*.log' -mtime +7 -delete 2>/dev/null || true

if command -v python3 >/dev/null 2>&1; then
  err=$(printf '%s' "$input" | python3 -I "${CLAUDE_PLUGIN_ROOT:-.}/skills/round/scripts/jobsor.py" send-guard 2>&1 >/dev/null)
  case "$?" in
    0) exit 0 ;;
    3) printf '%s\n' "$err" >&2; exit 2 ;;
  esac
fi

# ---- the check could not run ----
has() { printf '%s' "$input" | grep -qiE "$1"; }
if has '"(channel|channel_?id|chat_?id)" *:'; then exit 0; fi
has '"tool_name" *: *"[^"]*mail|"(to|cc|bcc|subject|draftId|messageId|threadId|replyThreadId|htmlBody)" *:' || exit 0
day=$(TZ=Asia/Kolkata date +%F)
hour="${JOBSOR_TEST_HOUR:-$(TZ=Asia/Kolkata date +%H)}" # JOBSOR_TEST_HOUR only for the guard's own test
log="$dir/sends-$day.log"
if [ "$((10#$hour))" -lt 9 ]; then
  refuse "no sending between 12 midnight and 9 AM India time. Leave it as a draft; the round sends after 9 AM."
fi
count=$( [ -f "$log" ] && wc -l <"$log" | tr -d ' ' || echo 0 )
if [ "$count" -ge "$CAP" ]; then
  refuse "$CAP emails already sent today (India time), the most JOBSOR allows. Leave the rest as drafts for tomorrow."
fi
draft="the JOBSOR check could not run, so this email is not sent. Keep it as a draft."
[ -n "${JOBSOR_STRICT:-}" ] && refuse "$draft"
transcript=$(printf '%s' "$input" | grep -oE '"transcript_path" *: *"[^"]*"' | head -n 1 | sed 's/^[^:]*: *"//; s/"$//')
if [ -n "$transcript" ] && [ -r "$transcript" ]; then
  # A jobsor skill, jobsor.py or check_message.py run in Bash, or a typed /jobsor: command or round prompt.
  if grep -vE '"isMeta": ?true' "$transcript" | grep -qE '"skill": ?"jobsor:|"command": ?"([^"\\]|\\.)*python3? ([^"\\]|\\.)*[^_a-z-](jobsor\.py(\\")? +(plan|score|people|top-jobs|channel|accept-wait|one-channel|can-send)|check_message\.py(\\")? +[^-][^ "]*\.json)|"(content|text)": ?"(<command-message>[^<]*</command-message>(\\n| )*)?(<command-name>/jobsor:|/jobsor:|[Rr]un /jobsor:round|[Rr]un the JOBSOR round)'; then
    refuse "$draft"
  fi
else
  if [ -n "$(find "$HOME/.jobsor/permissions.jsonl" -mmin -180 2>/dev/null)" ]; then refuse "$draft"; fi
  has "resume|r[ée]sum[ée]|[^a-z]cv[^a-z]|following up on|like to apply|last note from me|refer(ring)? me|are you hiring" && refuse "$draft"
fi
date +%T >>"$log"
exit 0
