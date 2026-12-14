# Every 5 minutes: for each open MR of mine whose newest pipeline failed, a headless Claude triages it
# and starts a new pipeline if a rerun can help. At most 5 failed pipelines in a row; each one is triaged once.
{ config, ... }:
let
  home = "/Users/${config.system.primaryUser}";
in
{
  launchd.user.agents.mr-ci-watch = {
    path = [
      "${home}/.local/bin"
      config.environment.systemPath
    ];
    environment = config.environment.variables // {
      HOME = home;
    };
    serviceConfig.StartInterval = 300;
    script = ''
      set -euo pipefail
      cd "$HOME/os" # triage reads CODEOWNERS and the quarantine lists from here; it only reads
      state="$HOME/.local/state/mr-ci-watch"
      mkdir -p "$state"
      while read -r iid url; do
        p=$(glab api "projects/:id/merge_requests/$iid/pipelines?per_page=5")
        jq -e '.[0].status == "failed" and all(.[]; .status != "running" and .status != "pending")
          and (length < 5 or any(.[]; .status != "failed"))' <<<"$p" >/dev/null || continue
        newest=$(jq -r '.[0].id' <<<"$p")
        [[ "$(cat "$state/$iid.triaged" 2>/dev/null)" == "$newest" ]] && continue
        echo "$newest" >"$state/$iid.triaged"
        # </dev/null: claude -p would otherwise eat the rest of the MR list
        claude -p "You run unattended, nobody answers. Merge request $url: its newest pipeline failed.
      Run the triage-ci-failure skill on its failed jobs. If a new pipeline would likely pass, start one." \
          </dev/null >/dev/null 2>&1 &
      done < <(glab api "projects/:id/merge_requests?state=opened&scope=created_by_me&per_page=100" | jq -r '.[] | "\(.iid) \(.web_url)"')
      wait # launchd kills leftover children when this script exits
    '';
  };
}
