# Ideas for better diagrams

Not a checklist. Most diagrams need two or three of these, not all.
The strange ideas come first on purpose. The basics are at the end, because everybody thinks of them anyway.
The project's own rules win over this file. Your own ideas are wanted just as much.

## Draw the thing, not boxes about the thing

- **Memory looks like memory.** Blocks next to each other in address order, sizes roughly to scale, a marker for each pointer.
- **A buffer is a row of cells** with the read and write position marked, drawn once before and once after the call.
- **A queue is a queue, a stack is a stack, a tree is a tree.** If the data has a shape, use it.
- **A byte layout is a strip** with offsets on top, not a class with fields.
- **A format string is the string itself** with brackets under its parts, not a parser flowchart.
- Tools for this are a plain table, a `map` or `json` block, or a row of rectangles. Check that the project accepts them.

## Make the invisible visible

- **Lock held:** a colored bar on the lifeline, or a band across the diagram, from lock to unlock. The reader sees the critical region as an area.
- **Watch a variable:** small notes on a lifeline that show one value as it changes: `refs = 1`, `refs = 2`, `refs = 0`. Like a debugger watch.
- **Blocking:** mark where a thread sleeps and what wakes it. A gap in the lifeline, labeled.
- **Cost:** mark the expensive steps. Each system call, each allocation, each copy. The cheap path and the costly path then look different.
- **Life and death:** show where a thing is created and where it is destroyed, in the diagram that uses it.
- **Boundaries crossed:** thread, process, privilege, component, safe and unsafe code. A line the arrows have to cross.
- **The race window:** two threads side by side, and the band of time in which the bad interleaving can happen.
- **How often:** thick for the path taken a million times, thin for the one taken at startup.

## Show what is not there

- **Not supported:** grey it out or cross it out, in the place where a reader would expect it. A missing box says nothing. A crossed-out box says "we know".
- **Deviation from the standard:** one marker, the same in every diagram, at the exact step that differs.
- **Cannot happen:** the transition that is not there, shown once with a reason, when readers will ask for it.
- **Out of scope:** context in grey, so nobody takes it for ours.
- **Lost on failure:** what is not undone, not flushed, not freed when it fails halfway.

## Tell a story

- **One running example for the whole chapter.** The same call, the same values, the same thread names in every diagram.
- **Comic strip.** Read only the figures and captions in order. Do they tell the chapter? A missing panel is a missing diagram. A panel that repeats is one too many.
- **Build-up.** Three small diagrams that each add one thing, instead of one that shows everything.
- **The bad ending first.** What goes wrong without the mechanism, then the same picture with it. Now the reader knows why it exists.
- **Diff diagram.** For "mode A and mode B": draw A, then draw B in the same layout with only the difference in color.
- **Small multiples.** Four cases as four tiny diagrams in the same layout. The eye finds the difference by itself.
- **Acts.** A long sequence has three or four named acts. Each act could be read alone.
- **Cast list.** Introduce the parties in the text before the diagram, one line each. The diagram then needs no explaining labels.
- **You are here.** A small copy of the overview with one box highlighted, at the start of each detail chapter. One shared source with a variable for the highlight.
- **Roles, not letters.** "Closing thread" and "flushing thread", not "Thread A" and "Thread B".

## More channels than color

- **Shape:** an actor, a database, a queue, a boundary. The kind of thing is visible before the name is read.
- **Position:** the caller is always on the left, the kernel always on the right. After two diagrams the reader stops reading the names.
- **Thickness and line style:** main path, side path, optional, later.
- **Size:** the thing the diagram is about is bigger than its context.
- **Numbers:** step numbers that the text uses too. "In step 4 the lock is already released."
- **Order in the source equals order in the picture equals order in the text.**

## Let the reader dig deeper

- **Vector output** instead of pixels, when the project allows it: sharp at any zoom, and the text can be searched. Propose it, do not switch it yourself.
- **Links:** a box links to its spec item, a function to its chapter. The diagram becomes a menu.
- **Tooltips:** detail on hover instead of detail in the picture.
- **Reference frames:** "see figure 7" inside a sequence, instead of repeating figure 7.
- **Diagram plus table:** the diagram shows the shape, a table below carries the exact numbers and names.

## Help the next reader and the next editor

- **Alt text.** One sentence that says what the diagram shows. For screen readers, for search, and for agents that read the docs.
- **How to read it.** One sentence in the text: "Time runs down. The red band is the time the lock is held."
- **The question, in the source.** A first comment line: `' Question: what happens when fclose() races with fflush(NULL)?`. The next editor knows what must not get lost.
- **The origin, in the source.** `' Mirrors: helpers.rs, flush_all_streams and retire_and_close`. The next reviewer knows what to check it against.
- **One shared file for the cast.** Names, order, shapes and colors of the parties, included by every diagram. Then they cannot drift apart.
- **Nothing that rots.** No line numbers, no counts that change every month, no names of private helpers, unless the diagram is about them.

## Use the diagram as a tool

- **Tester's view.** Every branch is a test, every transition is a test. A branch without a condition is a test nobody can write. Say so.
- **Assessor's view.** For each arrow: what if it fails, comes twice, comes late? If the diagram cannot answer for the important ones, add the answer.
- **Smell detector.** A diagram that cannot be made simple often shows a design that is not simple. Report that as a finding about the code, and leave the diagram honest.
- **Bug detector.** When the diagram and the code disagree, the code may be the wrong one. Report it, do not quietly redraw.
- **Backed by a run.** Where the program can run, compare the order in the diagram with a real trace or log.

## Replace it

- A **decision table** instead of an activity diagram with five nested branches.
- **Six lines of code with callouts** instead of a flowchart of those six lines.
- A **numbered list** instead of a sequence between two parties.
- A **table** for "function by behavior".
- **One sentence** instead of two boxes and an arrow.
- **Nothing.** The text was already clear.
- And the other way round: a paragraph that walks through five steps or three parties wants a diagram.

## Which kind

- **Sequence diagram:** several parties, and the order of messages is the point.
- **State machine diagram:** one thing with a life, and named states it rests in. If the "states" are steps, it is an activity.
- **Activity diagram:** one algorithm with decisions. With several actors: swimlanes, or a sequence diagram.
- **Class diagram, lightweight only:** what exists, what owns what. A few members, only those the point needs.
- Other kinds only when the project already uses them.

## The basics

- **Cut:** returns that say "ok", parameter lists, parties with one message, error paths that all do the same (one note instead), frames inside frames, notes that repeat the text.
- **Count:** more than about seven main elements is a warning, more than twelve means split.
- **Add:** who starts it, what comes out, the one failure that is different, conditions on branches, units on numbers, a legend when color or line style means something.
- **Words:** the same word as in the text and the code. Boxes are nouns, arrows are verbs, five words or fewer.
- **Layout:** one direction, the main path is a straight line, short arrows, no crossings, same things on the same level, fits the page width.
- **Group:** a box around a component, process or layer. A band for a phase. Not a box around everything.
- **Color:** only with a meaning, two or three accents, the same meaning in every diagram, from the project's palette, never as the only signal.
- **Caption:** states the point. "Fork while another thread allocates", not "Sequence diagram of fork".
- **Truth:** checked against the code, and say how.

## Toolbox for the implementer (PlantUML)

Look things up in the PlantUML documentation when unsure. Do not guess syntax.

- Direction and order: `left to right direction`, arrows like `-down->` and `-right->`, declare elements in the order you want them, `together { }`, `A -[hidden]-> B`.
- Sequence: `box "name" ... end box`, `== act ==`, `autonumber`, `activate A #color` for a lock bar, `create` and `destroy`, `rnote over A` for a watched value, `ref over`, `...` for a wait, `|||` for space, participant shapes (`actor`, `database`, `queue`, `boundary`, `control`, `entity`, `collections`).
- Activity: `partition "name" { }`, `|swimlane|`, `detach` or `stop` to end a side path, a color on one action.
- State: nested states for a shared region, `[*]`, `state "long name" as Short`.
- Class: `hide empty members`, `hide circle`, members only where needed.
- Emphasis: stereotypes styled by the project, a palette variable on one arrow or box, `legend`.
- Reuse: `!include` for the shared cast, variables and `!if` for the "you are here" highlight.
- Links and tooltips: `[[target label]]` and `[[target{tooltip} label]]`.
- When the layout fights back, change the structure (split, another kind, fewer elements) before stacking hidden links.
