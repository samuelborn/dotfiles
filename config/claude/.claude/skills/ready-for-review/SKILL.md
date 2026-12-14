---
name: ready-for-review
description: Get the current change in the os repo ready for review. Commit it in sensible chunks on a change-ETC-<n> branch, push, open the GitLab merge request (a second one in libc-interface if the change touches it), move the Jira story to Ready for Review, and print the R4R message and copy it to the clipboard.
argument-hint: "[ETC-<n>]"
disable-model-invocation: true
---

# Ready for review

Take the current change in the os repo to a merge request that is ready for review.
Calling this skill is the go-ahead to push, open the MR and move the Jira story.

The rules come from our [working agreements](https://gitlab.vi.vector.int/pes/msrp/orga/process/blob/main/doc/index.rst)
and from how the team works in recent MRs.

## Ticket

Take the key from the argument, else from this session:
the user usually pastes the story at the start.
If it is unclear, ask.

## Branch

`change-ETC-<n>`. The review bot rejects branches that do not start with `change-`.
If the name is taken by another MR of the same story, warn the user and add a short slug: `change-ETC-<n>-<slug>`.

## Commits

Chunks a reviewer can read one at a time. Not one per file, not one big commit.
For example: a preparing refactor, the change, its tests, regenerated files.
A rename or move gets its own commit, so git keeps the file history.

Message: title `ETC-<n>: <what changed>`, imperative, short.

## Main

Before the first push, rebase on the newest `main` (if not in a stacked diff: here merge the base).
Once pushed, never rebase or force push, it breaks the review history.
After resolving conflicts. If a conflict is not clear, ask.

Do not skip the pre-push hook.

## Merge request

- Full MR right away, never a draft.
- Title `ETC-<n>: <short summary>`. A bot links the MR to Jira by the key in the title.
- No description. The review bot fills it with the process checklist.
- Assignee: the user. No reviewers, no labels, no squash. Delete the source branch on merge.

## libc-interface

If the change also touches the `BSW/libc-interface` submodule, prepare two MRs:
one in libc-interface, one in os. The rules above hold for both.

1. In the submodule: commit on a branch with the same name `change-ETC-<n>` and push.
   Its integration tests run on the os branch of that name.
2. In os: add a commit that bumps the pin to the head of that libc-interface branch.
   Title `ETC-<n>: Bump libc-interface to <what changed>`.
3. Push os, then open both MRs.
   The os branch must be pushed before the libc-interface MR is opened,
   else its integration tests run on os `main`.
4. Open a thread in the os MR on the pin change (`BSW/libc-interface`, line 1):

   ```
   glab mr note create <os MR> --file BSW/libc-interface --line 1 -m "<text>"
   ```

   Text:

   ```
   The pin points at the head of the libc-interface branch for now (pes/msrp/libc-interface!<iid>). I will update it to the released version once the libc-interface side is merged.
   ```

Without libc-interface changes, skip this section.

## Jira

Assign the story to the user, unless it is already assigned to them.
If it is assigned to someone else, ask before changing it.

Move the story to **Ready for Review**, unless it is already there or further.

## Output

End with only this code block.
The line counts are the ones GitLab shows for the MR.

```
R4R (+<insertions> -<deletions>) <MR URL>
<one sentence>
```

With two MRs it is still a single message: libc-interface first, then os, then one sentence for both.

```
R4R (+<insertions> -<deletions>) <libc-interface MR URL>
R4R (+<insertions> -<deletions>) <os MR URL>
<one sentence>
```

The sentence is for humans: simple words, no ticket key.
It says what gets better, not every detail.
Name what the team knows the change by: the function, tool or component
(`sscanf`, `vaza`, ...) Do not paraphrase it.
Jargon means internal details of the fix (held bytes, radix, lookahead), not those names.

## Clipboard

Before the final message, copy the R4R message to the clipboard,
so the user can paste it into chat right away.
Put two versions on it, the chat app picks the one it can show:

- Rich text (HTML): each URL becomes a link whose text is the MR reference
  (`os!<iid>`, `libc-interface!<iid>`), lines end with `<br>`.
  Escape `&`, `<` and `>` in the sentence.
- Plain text: exactly the content of the code block.

```
osascript -l JavaScript - "<html>" "<plain>" <<'EOF'
ObjC.import("AppKit");
function run(argv) {
  const pb = $.NSPasteboard.generalPasteboard;
  pb.clearContents;
  pb.setStringForType($(argv[0]), $.NSPasteboardTypeHTML);
  pb.setStringForType($(argv[1]), $.NSPasteboardTypeString);
}
EOF
```

Example HTML:

```
R4R (+12 -3) <a href="https://gitlab.vi.vector.int/pes/msrp/os/-/merge_requests/1234">os!1234</a><br>sscanf now reads hex floats.
```
