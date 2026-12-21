# 1-D compaction (X pass)

**Module id:** module02-05-compact-1d
**Lab:** compact-1d
**Tracks:** A (implement) · B (browser lab)

## Slide 1 — Labels are not cells

Lab five placed every constraint node at its longest-path distance from the source. But those were labels on graph nodes, not cells. The cells never moved. This lab rewrites their real coordinates. That rewrite is the compaction pass.

## Slide 2 — The layout we start from

Our layout is the tiny chip from Lab two. Three cells, named A, B and C, and one wire, W. A starts at zero, B at eight, and C at sixteen. Wide empty gaps separate the cells. The whole layout starts twenty units wide.

## Slide 3 — Two steps are already done

The constraint graph already exists from Lab four. Both earlier steps stay exactly as they are. Nothing about them is rebuilt here. This lab adds the third step.

## Slide 4 — The pass in three steps

The compaction pass has three steps. Build the graph. Find the longest path. Rewrite the coordinates. One dimension means one axis. This lab runs the x axis.

## Slide 5 — Rewrite means the cells move

Rewrite means the geometry really changes. Each cell slides to the position its label gives. Think of books on a shelf, each sliding to its marked spot. After the rewrite, the labels and the cells agree.

## Slide 6 — Twenty, or smaller?

Cell B's label says five. B currently starts at eight, and its right edge sits at twelve. Pause and guess: after the rewrite, does the width stay twenty, or does it shrink?

## Slide 7 — It shrinks

It shrinks. Watch the cells slide, one by one. Cell A's label is zero, so A does not move at all. Its left edge stays at zero. A is already as far left as it can go.

## Slide 8 — One object at a time

The pass rewrites the objects in file order. A first, then B, then C, then the wire. File order means the order the objects are listed in. Each object moves exactly once.

## Slide 9 — B slides to five

Cell B starts at eight. Its label says five. B slides left by three squares. Its left edge stops at five, and its right edge at nine. B keeps its width of four.

## Slide 10 — C slides to ten

Cell C starts at sixteen. Its label says ten. C slides left by six squares. Its left edge stops at ten, and its right edge at fourteen.

## Slide 11 — The wire slides too

The wire W slides as well. Its left end moves from four to zero. Its right end moves from sixteen to twelve. W has a label too, so the pass moves it. Three of the four objects actually move.

## Slide 12 — Twenty becomes fourteen

Now measure the width again. Before the pass it was twenty. After the pass it is fourteen. Six units of width are gone. The chip around the layout never changed size. The layout's right edge moved from twenty to fourteen.

## Slide 13 — Still four, or smaller?

The gap between A and B was four squares. Pause and guess: after the pass, is that gap still four, or is it smaller?

## Slide 14 — Exactly the minimum

Smaller. Much smaller. Each gap lands exactly on the minimum gap. Our layout's minimum gap is one square. Not zero, and not two either.

## Slide 15 — As far left as allowed

Why exactly the minimum? Each cell slides left until a rule stops it. Here, the stopping rule is the minimum gap.

## Slide 16 — Gap A B, four to one

The gap between A and B was four. It is now exactly one. A ends at four, and B starts at five. The empty space between them shrank by three squares.

## Slide 17 — Gap B C, four to one

The gap between B and C was four too. It is now exactly one as well. B ends at nine, and C starts at ten. That gap shrank by three squares too.

## Slide 18 — Still legal

The layout was legal before the pass. It must stay legal after. Lab three's spacing check allows a gap exactly at the minimum. Both cell gaps sit exactly there, so the layout is still legal.

## Slide 19 — The improved flag

The pass also reports a flag called improved. It is true only when the after span is strictly smaller than the before span. Our pass shrank the layout, so the flag is true. The lab readout and the checker both print this flag.

## Slide 20 — Already compact?

On our layout, improved is true. Pause and guess: if the layout were already compact, would improved still be true?

## Slide 21 — No, fourteen stays fourteen

No. An already compact layout keeps its width. Fourteen stays fourteen. Nothing can move any closer, so improved is false. The pass ran, but it had nothing to do. The examples folder has this instance, already compact.

## Slide 22 — The pass can even grow

The pass can even make a layout wider. Another example instance has two cells that touch. The rules push them apart to the minimum gap. A span of eight grows to nine. Growing is rare, but it can happen.

## Slide 23 — Labels between squares

Labels do not always land on a square. A longest path can end between two squares. The rewrite must round each position to a whole square. Otherwise cells would sit between squares.

## Slide 24 — Half rounds to even

The rounding rule is half to even. Two point five rounds to two. Four point five rounds to four. Every implementation must round the same way.

## Slide 25 — Same layout, same result

The pass is also deterministic. The same layout always gives the same result. There is no randomness anywhere in the pass. Run it twice and nothing changes. You can replay it as often as you like.

## Slide 26 — A bigger minimum gap

The minimum gap changes the answer too. A third example sets the minimum gap to three. Each gap then lands on three. The width drops only to eighteen, not fourteen. The same cells face a stricter rule. A larger minimum gap means less shrinking.

## Slide 27 — Did any height change?

Every cell slid to the left. Pause and guess: did any cell's height change?

## Slide 28 — No height changes

No height changes. A pure x pass never rewrites a y coordinate. Every cell keeps its exact height on the chip.

## Slide 29 — Every y value stays

A still starts at height two. B still starts at height two. C still starts at height one. The wire stays at height seven. Not one y value moved during the whole pass.

## Slide 30 — Narrower, just as tall

The layout is narrower, but just as tall. Its width dropped to fourteen. Its height is still six. The pass made the layout tighter, not flatter.

## Slide 31 — Remember

Remember the pass: build the graph, find the longest path, rewrite the coordinates. The width dropped from twenty to fourteen. The gaps landed exactly on one. Improved is true only when the span strictly shrinks. And a pure x pass never touches a y coordinate.

## Slide 32 — Your turn

In the browser lab, run the x pass and watch the width counter drop to fourteen. Step through the replay and watch each cell slide. In Python, run the checker on the tiny instance. It prints the same twenty to fourteen, and improved true. Then open the example instances and watch the flag change.

## Slide 33 — One axis done

One axis is compact now. The y axis is untouched, so the layout is narrower but just as tall. The next lab runs x then y, and reports the final width and height. That remaining axis is the next lab's job.

## Slide 34 — A second pass?

The width is fourteen, and every gap sits at one. Think about what the rules still allow. Pause and guess: would a second x pass shrink the width below fourteen?
