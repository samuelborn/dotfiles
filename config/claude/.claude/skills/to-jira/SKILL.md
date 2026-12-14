---
name: to-jira
description: Turn the current story (a bug or a piece of work) into a Jira issue in the CT ETC project, linked to an epic.
disable-model-invocation: true
---

# Create a Jira issue from the current story

Turn what we found or discussed in this session into one Jira issue.
How you write it is up to you. The rules below are the parts that must be right.

## Why care

The MCP server and the REST API accept issues that the web form would reject.
Agents have created tickets with no epic, raw Markdown in the description,
time estimates, and duplicates.
Our issues must look like ones a person made in the web form.

## First: look for a duplicate

Do this before anything else. Do not draft, and do not pick an epic, until it is done.

Search ETC with `jira_search`, for example:

```
project = ETC AND text ~ "<keyword>" AND (statusCategory != Done OR resolved >= -90d) ORDER BY updated DESC
```

- One search is not enough. Run a few with different keywords:
  the component or function name, the error message, the symptom in other words.
- For bugs, also read the open issues in the bug epic: `"Epic Link" = PRFENIX-495 AND statusCategory != Done`.
- Titles can mislead. Read the description of every close hit.

Then:

- **An open issue covers the same thing**: stop. Show it to the user and create nothing.
  If this session found something new, offer to add it as a comment.
- **Only a recently closed issue matches**: show it and ask the user
  whether this is a regression that needs a new issue.
- **Related but not the same**: go on, and name the related issues in the draft
  so the user can judge.
- **Nothing found**: go on, and tell the user in the draft which searches you ran.

## Must be right

- **Project** `ETC` ("CT ETC"), **issue type** `Story`, also for bugs.
- **Epic Link** (`customfield_10005`) is always set.
  Bugs go to `PRFENIX-495`.
  For other work, look at similar recent ETC issues for a fitting epic.
  If you are unsure, ask the user.
- **Priority** `Medium` and **Requested Maturity Level** (`customfield_12223`) `Concept`,
  unless the user says otherwise.
- **No time estimate.** Leave fields the web form leaves empty empty
  (story points, sprint, labels, components, assignee …) unless the user asks.
- **The user sees the draft** (title, epic, description) and says yes before you create it.

## Readers are humans

Keep it short, use simple language, drop the jargon.
Write for a teammate who was not in this session.

## Bugs

Title: `🐞 Bug-Fix: <Description>`.

Description sections:

- **Reproduce**: how to make the bug happen.
  Best case: a runnable test case that can also prove the fix.
  Attach it if it is a file.
- **Expected Result**: how the system should behave.
- **Actual Result**: what actually happens.
- **Preliminary Analysis** (optional): only what is hard to figure out
  or context that is not in the code. Keep it short,
  the fixer's agent can read the code itself.
  Double-check every statement.

## Description format

`jira_create_issue` and `jira_update_issue` convert the description from Markdown to Jira markup.
So write Markdown, never Jira markup (`h1.`, `{{…}}`, `{code}`):
the converter mangles it, for example `# item` turns into a heading.
Bold (`**…**`) and Markdown tables do not always convert, so avoid them.

## Check after creating

Read the issue back and compare it with the rules above.
Make sure the epic stuck and the stored description is proper Jira markup
(`h1.` headings, no leftover Markdown).
Fix anything wrong right away and check again.
Never delete an issue. If you cannot fix it, tell the user what is wrong.

Finish with the issue link: `https://jira.vi.vector.int/browse/<KEY>`.
