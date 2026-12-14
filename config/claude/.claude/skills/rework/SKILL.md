---
name: rework
description: Go through the open review threads of the current GitLab merge request, check each one, fix what is valid, and propose a reply.
argument-hint: "[MR iid]"
disable-model-invocation: true
---

Get the open threads of the MR (the argument, else the MR of the current branch):

```
iid=$(glab mr view -F json | jq .iid)
glab api --paginate "projects/:id/merge_requests/$iid/discussions?per_page=100" |
  jq -s 'add | map(select(any(.notes[]; .resolvable and (.resolved | not))))'
```

Check each thread before you believe it: reproduce it, run it, or read the code.
Read the whole thread, not only the first note.

Implement your proposal, unless you reject the comment or it needs a decision from me.
Check if other parts of the code might share the same problem.
Do not commit.

Then print this for every thread, and nothing else:

```
## <n>. <file:line>

> <original comment, word for word>
> - <bullet points explaining in ultra simple language what this means. >

### Solution: 
<what you changed, or why not>

**Alternatives**: <*only* if there are real ones>

**Reply**: <short comment I can post, sometimes as simple "done" is enough>
```

Do not post or resolve anything. I do that myself.
