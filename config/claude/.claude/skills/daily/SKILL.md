---
name: daily
description: Before my daily, estimate the time I spent per Jira ticket since the last daily from my Claude chats, find the status of each ticket, and after I confirm, post the worklogs and fix the Jira status.
disable-model-invocation: true
---

Book my time since the last daily, which is at 9:30 on the last workday (on Monday that is Friday).
If an argument is given, start on that day instead.

1. Run `sessions.py` from this folder (optional argument: `YYYY-MM-DD`).
2. Search Jira for my tickets in progress, and for tickets I touched in that time.
3. Match each session to a ticket by branch (`change-ETC-1234`), folder (`~/1234`) or topic.
4. Estimate the time per ticket. Add a fair share for work around the chat (reading, pushing, MR comments).
   Lean towards higher estimates, so that thinking time is included too. Round to 15 minutes.
5. Decide the real status of each ticket from everything you know:
   the chats, Jira, and GitLab (`glab`, host `gitlab.vi.vector.int`, the MR title starts with the ticket key).
   Use what fits best, for example:
   - in Arbeit: no MR yet, or a draft.
   - bereit für Review: MR is open, nobody looked at it yet.
   - im Review: someone is reviewing.
   - in Rework: there are review comments to address, not merged yet.
   - reviewed: I reviewed a story of someone else.
   - gemergt: all MRs are merged.
6. For my own tickets, compare with the Jira status.
   If it does not match, plan a transition to the closest Jira status (`jira_get_transitions`).
   Only move tickets forward in this order: Ready → In Progress → Ready for Review → In Review → Done.
   Never move one back, e.g. not from Ready for Review to In Progress.
   Never move a ticket to Done.

Rules:

- Reviews go on the ticket I reviewed, also when it belongs to someone else.
- Every ticket gets its own time. Never fold one ticket into another.
- Leave out entries under 5 minutes, also for sessions without a ticket.
- Infer as much as you can. Ask only when you are really unsure.

Output in German, and nothing else:

1. One table with the columns id, time, status, description (`id`, `Zeit`, `Status`, `Beschreibung`).
   - The status is the one from step 5, short and in German.
     If Jira needs a change, add it, e.g. `im Review (Jira: In Progress → In Review)`.
     Jira status names stay as they are.
   - The description says what I did and the outcome, in keywords like a speaking note for the daily.
     No full sentences, one line, at most about 10 words.
   - Add one row per topic without a ticket at the end, all in italics, with `-` as id and status.
     Sessions on the same topic share one row, e.g. all work on one skill.
   - In the header, write the total of the ticket rows instead of "time", e.g. `| id | 5h | Status | Beschreibung |`.
2. 0 to 3 open questions. Most days need none. Phrase each one as a yes/no question where "yes" is what you recommend. End each one with `-> Ja`.
3. A last line with only: "Zeiten auf Jira loggen?"

Never post or transition without my yes, also when there are no questions.
A plain "ja" or "yes" means: accept all recommendations, post the worklogs and do the transitions.
Post with `jira_add_worklog`, started at the first work block of that ticket.
