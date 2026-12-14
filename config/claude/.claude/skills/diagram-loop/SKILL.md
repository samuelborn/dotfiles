---
name: diagram-loop
description: Improve diagrams in a loop. Fresh reviewers look at the rendered images, a different agent makes the changes, rival drafts compete, and a blind before/after check plus a reader quiz keep only what got better. Use when asked to improve, polish or review diagrams (PlantUML, Mermaid, ...).
argument-hint: "[files or folders] [max rounds] [quick]"
---

Arguments: `$ARGUMENTS`.

- Diagrams: the files or folders named there.
  If none are named, take the diagrams this branch changed or added, including untracked ones. If there are none, ask.
- Max rounds: a number in the arguments, otherwise 6.
- `quick`: two rounds, no contests, no wildcard reviewer.

## Roles

You are the conductor. You render, measure, copy files and pass messages.
You never judge a diagram and you never edit one.

Every other role is a fresh agent (`general-purpose`) with one role, used once.
An agent that reviewed, sorted or judged never edits. An agent that edits never reviews, sorts or judges.
New agents every round, so nobody defends their own earlier work.

| Role | Gets | Never gets |
| --- | --- | --- |
| Quiz writer | text, code | |
| Reader | images and captions | source, text, code, `ideas.md` |
| Designer | images, source, the numbers from `measure.py`, `ideas.md` | the quiz |
| Expert | images, text, code, `ideas.md` | the quiz |
| Wildcard | images, captions, text, one card per diagram | the quiz |
| Sorter | all findings, quiz answers and key, text, the log | |
| Drafter | one diagram, one brief, the render command, `ideas.md` | the other drafts |
| Implementer | the picked findings, sources, the render command, `ideas.md` | the quiz, the reviewers' raw output |
| Judge | images under neutral names | which one is new, who made it |

`ideas.md`, `wildcards.md` and `measure.py` are next to this file. Give agents absolute paths.
Tell every agent that `ideas.md` is a list of starting points and that its own ideas are wanted just as much.

## 0. Prepare

1. For each diagram find: the source, the page that shows it, its caption, and the code or spec it describes.
2. Find out how the project renders its diagrams, and render the same way, with the same style and palette files.
   Layout and colors depend on them, so a plain render shows the wrong picture.
3. Collect the project's own rules for diagrams (guidelines, `AGENTS.md`, style files, ...).
   Every agent that proposes or makes changes gets them. They win over `ideas.md`.
4. Make a scratch folder outside the repo. Everything that is not a source file goes there.
5. **Quiz.** One agent reads the text and the code and writes `quiz.md`:
   per page about three questions per diagram, with the answers.
   A reader should be able to answer them from the figures and captions of that page alone.
   Questions are about what matters: order, who holds what, what happens on failure, what is not supported. Not about label trivia.
   The quiz stays the same for all rounds. Its score is how you know the diagrams got better and not just different.
6. With more than about 12 diagrams, split them into groups by chapter.
   Each group gets its own designer, expert and implementer. One extra expert looks at the whole set.

## Rounds have a theme

Do not polish what will be deleted. The sorter picks findings that fit the theme of the round:

1. **Truth and need.** What is wrong, what is missing, which diagram should not exist, which one is missing.
2. **Form.** Another kind of diagram, split, merge, another way to show it. Contests happen here.
3. **Reading.** Layout, grouping, emphasis, color, labels, size on the page.
4. **Set.** The story across the figures, one cast, one vocabulary, captions, alt text, question and origin comments in the source.
5. From here on: anything.

A wrong fact is always picked, whatever the theme.

## Each round

### 1. Snapshot, render, measure

Copy the diagram sources and the pages that show them to `round-N/src-before/`. They may be untracked, so do not count on git.
Render every diagram to `round-N/before/`.
Run `measure.py --page-width <width of a figure on the page> round-N/before <source folder>` and keep the table.

### 2. Review

Start the reviewers in parallel. They only read.
A reviewer must open every image, one at a time. A review of the source alone does not count.

- **Reader.** A different person every round:
  the newcomer, the tester who must write tests from it, the developer who debugs a hang at night,
  the skimmer who reads only figures and captions, the safety assessor.
  For each diagram: say in two or three sentences what it tells you. Name the first three things your eye went to.
  What did you guess, what could you not read?
  Only after that: answer the quiz. For each answer say which figure gave it, and `sure`, `guessed` or `cannot tell`.
- **Designer.** Is it the right kind of diagram, and is there a better way to show this than a diagram of that kind?
  Then layout, grouping, emphasis and size. Every flag in the measure table needs an answer.
  Sketch the better version where the current one cannot be saved.
- **Expert.** Is it true? Compare with the code and the text, and say how you checked.
  Then argue for each diagram that it should be deleted. It stays only if you can say what the page loses without it.
  Where does the text need a diagram that is not there?
  If the diagram and the code disagree, or the diagram cannot be made simple because the code is not, report that as a finding about the code.
- **Wildcard.** Draw one random card from `wildcards.md` for each diagram (`shuf -n 1`) and give it to this reviewer.
  It answers the card seriously and makes at most one proposal per diagram. "The card gave nothing" is a valid answer.

A finding names the diagram, the problem, the change, and its size:
`tweak`, `rework`, `other kind`, `split`, `merge`, `remove`, `new diagram` or `not a diagram`.

### 3. Sort

One agent merges the findings and picks what to do.

- It scores the quiz against the key. Every wrong or `cannot tell` answer becomes a finding.
  It describes what the reader could not see, and does not pass on the question itself. Otherwise the implementer paints the answer into the picture.
- It compares what the reader said each diagram tells with what the text says it shows. A difference is a finding.
- A quiz answer that was right in an earlier round and is wrong now goes first.
- It drops findings that fight each other, and findings the log shows were tried and reverted, unless the new idea is really different.
- It prefers one bold change over five small ones on the same diagram.
- It may call a **contest** for up to three diagrams per round, where a tweak will not do.
- A valid answer is that nothing is worth changing.

### 4. Contest

For each contested diagram start three drafters in parallel. Each gets a different brief, for example:
"half the elements", "another kind of diagram", "one concrete example with real values", "draw the data, not the calls",
or a brief taken from a finding. Each draws its version from scratch in `round-N/contest/<name>/`, not in the repo.
A judge gets the current image and the drafts under neutral names, plus the caption, and picks one.
If a draft wins, copy it over the source. The implementer then fits caption and text to it.

### 5. Implement

One agent makes the picked changes. It:

- renders after each change and looks at the result, until the picture shows what was asked for,
- keeps the page correct: caption, the sentences that point at the diagram, references to removed or new files,
- changes no fact, unless a finding says the fact is wrong,
- may skip a finding with a reason, for example when it would make the diagram wrong.

### 6. Render and build

Render everything to `round-N/after/` and measure again. If the project has a doc build, run it.
Send render or build errors back to the same implementer.

### 7. Blind check

For each changed diagram copy the old and the new image to `round-N/blind/<name>/A.png` and `B.png`.
Flip a coin for which is which and keep the mapping to yourself.
A judge gets the pairs and the captions and answers per pair: `A`, `B` or `same`, with one sentence why.
The question is "which one would you rather find in the document?".
For a removed, added or replaced diagram the judge gets the two versions of the page instead.

### 8. Keep or revert

- New wins or `same`: keep.
- Old wins: restore the files from `src-before`.
  Exception: a change that fixed a wrong fact stays, and the judge's reason goes to the next round as a finding.

### 9. Log

Add to `log.md` in the scratch folder: the theme, the quiz score, what was picked, kept, reverted and why, what was skipped.
The next sorter gets it, so the loop does not flip back and forth.

## Stop

Stop after the max rounds, or when themes 1 to 4 each had a round and the last round kept nothing.
A themed round in which the sorter picks nothing is done. Go on to the next theme.

## Report

- The quiz score per round, and the measure table of the first and the last render.
- Per diagram: what changed and why. What was removed, added or replaced by something that is not a diagram.
- What was tried and reverted, and what the reviewers still do not like.
- Findings about the code or the design that the diagrams brought up.
- Proposals that need a decision from me, such as vector output or a shared file for all diagrams.
- The paths of the first `before` and the last `after` folder.

Do not commit.
