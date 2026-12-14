# Writes a summary of last month's Claude Code chats to OneDrive as claude-YYYY-MM.md.
# Runs daily at 10:00 and skips months already done, so a Mac that is off on the 1st catches up.
{ config, pkgs, ... }:
let
  home = "/Users/${config.system.primaryUser}";
in
{
  launchd.user.agents.claude-monthly-summary = {
    path = [
      "${home}/.local/bin"
      pkgs.jq
      config.environment.systemPath
    ];
    environment = config.environment.variables // {
      HOME = home;
    };
    serviceConfig.StartCalendarInterval = [
      {
        Hour = 10;
        Minute = 0;
      }
    ];
    script = ''
      set -euo pipefail
      m=$(/bin/date -v1d -v-1m +%Y-%m)
      out="$HOME/Library/CloudStorage/OneDrive-VectorInformatikGmbH/claude-monthly-summary/$m.md"
      [ -e "$out" ] && exit 0
      # one line per prompt or answer: "day<TAB>who in dir: text"; no tool output, subagents or headless `claude -p` runs
      chats=$(jq -rR --arg m "$m" 'fromjson? | select((.type == "user" or .type == "assistant") and .toolUseResult == null and (.isSidechain or .isMeta or .entrypoint == "sdk-cli" | not))
        | (.timestamp | sub("\\.[0-9]+"; "") | fromdate | strflocaltime("%F")) as $d | select($d | startswith($m))
        | (.message.content | if type == "string" then . else map(.text? // empty) | join(" ") end | gsub("\\s+"; " ") | .[:4000]) as $t
        | select($t != "" and ($t | startswith("<") | not)) | "\($d)\t\(.type) in \(.cwd): \($t)"' "$HOME"/.claude/projects/*/*.jsonl)
      mkdir -p "$(dirname "$out")"
      for d in $(cut -f1 <<<"$chats" | sort -u); do
        printf '\n## %s\n\n' "$d"
        grep "^$d" <<<"$chats" | claude -p "Below are my Claude Code chats from $d. Summarize what I worked on:
      one ### heading per task, 2-4 short bullets with what was done and the outcome.
      Keep Jira keys, MR numbers and repo names. Output only markdown."
      done >"$out.tmp"
      mv "$out.tmp" "$out"
    '';
  };
}
