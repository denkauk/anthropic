# BES annotation placement

A prototype that places tags and leaders on engineering drawings. It takes a snapshot archive and writes placements as JSON, plus a metrics file.

## Run without Claude

You need Python 3.10 or newer. No key is needed and nothing leaves the machine. The second command recalculates both drawings in `results/` and takes about 7 minutes:

```sh
python -m pip install -r requirements.txt
python main.py --no-claude
```

Checks:

```sh
python atlas_test.py
python -m unittest
```

## Run with Claude

You need a Claude API key and permission from BES: this command sends the atlas, pictures of drawing 02 and element ids to the Claude API.

**1. Install the packages as above and set the key in the same terminal**

Windows PowerShell:

```powershell
$env:ANTHROPIC_API_KEY="your key"
```

macOS or Linux:

```sh
export ANTHROPIC_API_KEY="your key"
```

The key works only in this terminal window. Do not write it into the code or this file. Without a key `python main.py` stops with `ANTHROPIC_API_KEY is not set in this terminal` and sends nothing.

**2. Run everything with one command**

```sh
python main.py
```

The command asks whether BES has allowed sending the data. Type `y` to continue; with any other answer nothing is sent.

Claude reads the atlas and classifies its 32 rules, then works on the tags that are still missing. It starts from the finished results in `results/`, so the solver does not run again. If a result is missing, it is calculated first.

The output is in `results_claude/`. A new run overwrites the folder. The four live runs of 18 December 2026 are kept in `live_runs/`.

| File | Contents |
|---|---|
| `summary.json` | tags before and after, errors, cost, accuracy on the atlas |
| `02_result.json`, `03_result.json` | results for the viewer |
| `02_result.agent.json` | every step of the agent |
| `atlas_rules.json`, `atlas_rules.report.json` | rules read by Claude and their score |

The agent stops after 40 steps or $1 per drawing; `--max-steps` and `--max-usd` change this. The default model is `claude-sonnet-5-5`; `--model claude-opus-5-5` uses another one.

### Which commands need a key

| Command | Key | What it does |
|---|---|---|
| `python main.py --no-claude` | no | the solver calculates both drawings |
| `python main.py --no-claude --fast` | no | the same without the last step: 465 tags on 02; replaces the files in `results/` |
| `python main.py` | yes | Claude classifies the atlas and tries to add missing tags |
| `python weights.py` | yes | Claude proposes weights of the score |
| `python weights.py --random` | no | the same with random weights |
| `python atlas_test.py` | no | check on the 32 atlas scenes |
| `python -m unittest` | no | tests |

The original drawings and the atlas PDF are in `data/`; keep them private.

## Results on the original drawings

| | 02, first version | 02, current | 03, first version | 03, current |
|---|---:|---:|---:|---:|
| Tags placed | 404/546 (74.0%) | **498/546 (91.2%)** | 246/259 (95.0%) | **259/259 (100%)** |
| Leaders touching other geometry | 294 of 404 (73%) | 385 of 498 (77%) | 154 of 246 (63%) | 151 of 259 (58%) |
| Contacts with other geometry, per leader | 3.57 | 3.69 | 1.82 | 1.46 |
| Mean leader length, mm | 13.23 | 16.44 | 9.13 | 7.63 |
| Validator errors | 0 | 0 | 0 | 0 |

The current version takes 379 s on 02 and 36 s on 03 (2-core Linux).

The last step, which groups missing tags, costs time and leader length. `python main.py --no-claude --fast` skips it:

| 02 | Full | `--fast` |
|---|---:|---:|
| Tags placed | 498 (91.2%) | 465 (85.2%) |
| Contacts with other geometry, per leader | 3.69 | 3.42 |
| Mean leader length, mm | 16.44 | 13.68 |
| Leaders longer than 30 mm | 101 | 74 |
| Runtime, s | 379 | 121 |

On 03 both give the same result, because no tags are missing. Outputs: `results/` full, `results_fast/` with `--fast`, `results_straight/` with straight leaders only (454 tags on 02), `baseline_v1/` first version.

### All runs

Drawing 02, 546 tags to place. No run has validator errors.

| Run | Tags | Mean leader, mm | Leaders longer than 30 mm | Contacts per leader | Time, s | Cost |
|---|---:|---:|---:|---:|---:|---:|
| First version | 404 | 13.23 | 53 | 3.57 | 30 | $0 |
| Straight leaders only | 454 | 12.73 | 57 | 3.46 | 67 | $0 |
| `--fast`, without the last step | 465 | 13.68 | 74 | 3.42 | 121 | $0 |
| **Current, main result** | **498** | 16.44 | 101 | 3.69 | 379 | $0 |
| Agent, Sonnet 5.5 | 503 | 16.72 | 105 | 3.76 | +107 | $0.25 |
| Agent, Opus 5.5, run 1 | 502 | 16.61 | 102 | 3.73 | +155 | $0.53 |
| Agent, Opus 5.5, run 2 | 503 | 16.68 | 105 | 3.74 | +158 | $0.40 |
| Agent, Opus 5.5, run 3 | 503 | 16.66 | 105 | 3.76 | +151 | $0.50 |
| Agent tools without a model, each tag alone | 503 | 16.72 | 105 | 3.80 | +44 | $0 |
| Same, then with neighbouring tags | 508 | 17.01 | 107 | 3.73 | +177 | $0 |
| Same, with the column limit raised to 120 mm | 509 | 17.48 | 108 | 3.79 | +270 | $0 |
| Missing tags only, free places up to 120 mm | 499 | 16.48 | 102 | 3.70 | +22 | $0 |
| Distance limit 120 mm | 477 | 15.78 | 90 | 3.95 | 525 | $0 |
| Distance limit 200 mm | 488 | 20.37 | 118 | 4.01 | 832 | $0 |
| 200 mm for single tags only | 486 | 19.45 | 116 | 3.99 | 594 | $0 |
| 200 mm for columns only | 498 | 16.44 | 101 | 3.69 | 541 | $0 |
| Best weights proposed by Claude, Sonnet 5.5 | 494 | 14.42 | 83 | 3.83 | 471 | $0.016 |
| Best random weights | 495 | 16.15 | 101 | 4.01 | 398 | $0 |

A plus sign means time on top of the 379 s of the current result. The time of the two rows with weights does not include the search for them. Seven more sets of weights are compared below, with 482 to 494 tags. The rows with 120 mm for columns and for missing tags give the same number of tags with 200 mm.

Drawing 03, 259 tags to place:

| Run | Tags | Mean leader, mm | Contacts per leader |
|---|---:|---:|---:|
| First version | 246 | 9.13 | 1.82 |
| Straight leaders only | 259 | 7.31 | 1.49 |
| **Current, main result** | **259** | 7.63 | 1.46 |
| Four agent runs, nothing to add | 259 | 7.63 | 1.46 |
| Distance limit 120 and 200 mm | 259 | 7.63 | 1.46 |
| Six other sets of weights | 259 | 7.40 to 7.84 | 1.41 to 1.47 |

### How far a tag may be from its element

The task description, the drawing settings and the atlas set no limit, so 60 mm is our choice. Distances grow by about 1.6 times per step: fine near the element, coarse far from it. Columns of grouped tags may stand up to 85 mm away. Larger limits were tested on 02 without a model:

| Limit | Tags | Mean leader, mm | Longest leader, mm | Leaders longer than 85 mm |
|---|---:|---:|---:|---:|
| **60 mm, current** | **498** | 16.4 | 86 | 4 |
| 120 mm | 477 | 15.8 | 171 | 13 |
| 200 mm | 488 | 20.4 | 192 | 38 |

Leaders may not cross, so one long leader blocks space for several other tags. Here the limit for columns was raised as well, to 120 and 200 mm. Raising only the column limit to 200 mm changes nothing: the result is the same. The result for 03 does not change in any of these tests.

The agent does not gain from a larger column limit either: all 70 changes tried in Opus run 3 give the same answers with 85, 120 and 200 mm.

Other values chosen by us: a contact with another element costs as much as 12 mm of leader, anchors are sampled every 5 mm, and the placement is repeated 12 times.

### Would other weights place more tags

Other weights were tried on 02 without a model. None of them placed more tags. `weights.py` automates the search and can ask Claude for proposals, see "Weight proposals" below.

| Contact / diagonal / elbow | Tags before the last step | Tags | Mean leader, mm | Contacts per leader |
|---|---:|---:|---:|---:|
| **12 / 2 / 1, current** | **465** | **498** | 16.4 | 3.69 |
| 9 / 2 / 1 | 464 | 494 | 16.4 | 3.87 |
| 48 / 2 / 1 | 459 | 493 | 16.6 | 3.74 |
| 12 / 2 / 10 | 461 | 491 | 16.5 | 3.46 |
| 12 / 8 / 1 | 462 | 489 | 16.4 | 3.84 |
| 24 / 8 / 10 | 452 | 489 | 16.2 | 3.64 |
| 24 / 2 / 1 | 460 | 488 | 17.5 | 3.77 |
| 12 / 8 / 10 | 456 | 482 | 15.1 | 3.56 |

The weight of the anchor shift is 0.12 in this table. Nine more sets were tried only up to the last step, where the current weights place 465 tags:

| Contact / anchor shift / diagonal / elbow | Tags before the last step | Mean leader, mm | Contacts per leader |
|---|---:|---:|---:|
| 12 / 0.12 / 2 / 0 | 465 | 13.7 | 3.42 |
| 3 / 0.12 / 2 / 1 | 460 | 13.6 | 4.31 |
| 12 / 1 / 2 / 1 | 460 | 13.7 | 3.89 |
| 16 / 0.12 / 2 / 1 | 459 | 15.7 | 3.90 |
| 12 / 0.12 / 0 / 1 | 457 | 12.7 | 3.42 |
| 6 / 0.12 / 2 / 1 | 456 | 13.8 | 4.21 |
| 0 / 0.12 / 2 / 1 | 455 | 12.2 | 4.65 |
| 12 / 0.5 / 2 / 1 | 455 | 13.0 | 3.61 |
| 12 / 0 / 2 / 1 | 449 | 14.6 | 4.01 |

- The atlas scenes cannot guide the choice: all 13 sets tried on them pass 32 of 32.
- The search is not exhaustive, so a better set may exist. Code checks one set in about 5 minutes for free, and a set proposed by a model needs the same check.

## Results on the 32 atlas patterns

**The solver places all targets without atlas defects in 32 of 32 scenes.** `atlas_test.py` prints the table and writes `atlas_report.json`.

- `atlas_scenes.py` rebuilds the scenes from the vector shapes in the PDF. Tag counts, leader intersections and mean leader lengths of all 64 layouts match the numbers printed in the atlas.
- A defect is a missing tag, a validator error, or a leader that touches another element.
- The PDF does not state which anchors may move. An anchor is treated as movable only if one of the two drawn layouts moves it along its element.
- Style preferences, such as aligned groups (P02, P11) and horizontal landings (P24), are not scored. The solver prefers the shortest local leader and aligns tags only when it groups missing ones in the last step.

The scenes are much sparser than the real drawings, so this result shows that the rules are implemented, not that dense areas are solved.

### Where each atlas rule is in the code

A hard rule can never be broken in a result. A penalty only makes a place more expensive, so dense areas can still have long leaders and contacts with other elements.

| Rule | Patterns | Type | Code |
|---|---|---|---|
| Tag does not cover geometry | P16 | hard | `candidates.py`, `Drawing.touches_geometry` |
| A hole in a fill is free space | P22 | hard | `drawing.py`, `element_shape` |
| Tags do not overlap | P17 | hard | `placement.py`, `collide` |
| Leaders do not touch other tags or leaders | P12, P14, P21, P23 | hard | `placement.py`, `collide` |
| Tag and leader stay inside the viewport | P18, P31 | hard | `candidates.py`, `candidates_at` |
| Existing annotations are obstacles | P08, P29 | hard | `drawing.py`, `touches_annotation` |
| Leader ends at the middle of a tag side | P19 | hard | `candidates.py`, `candidates_at` |
| Leader starts on its own element, at an allowed point | P04, P09, P20 | hard | `candidates.py`, `anchor_points` |
| Leader avoids other elements | P03, P06, P07, P27, P28, P30 | penalty | `candidates.py`, `CONTACT_COST` |
| Tag stays near its element | P01, P05, P10, P13, P15, P26 | penalty | `candidates.py`, leader length in `leader_cost` |
| No unnecessary bends | P25 | penalty | `candidates.py`, `ELBOW_COST` |
| As many tags as possible | P32 | first goal | `placement.py`, `quality`; 48 tags are missing on 02 |
| Aligned groups | P02, P11 | partly | `editor.py`, only for tags placed in the last step |
| Horizontal landing | P24 | no | not implemented |

`editor.py` follows the same rules when it groups tags, and `validation.py` checks all the hard ones again in the finished file. There is no separate staircase routine for P14; its scene passes because leaders may not cross. The search is greedy, so the best possible result is not guaranteed.

## How it works

1. **Load.** Geometry goes into a spatial index (Shapely `STRtree`).
2. **Candidates.** Anchor points are sampled about every 5 mm along the allowed segments (at most 24 intervals per segment). Around each point the solver tries 8 directions at 8 distances and drops positions that touch geometry or leave the viewport. If a diagonal leader touches another element, two orthogonal routes with one elbow are added as alternatives.
3. **Score.** Leader length, contacts with other elements, distance from the default anchor, and small penalties for diagonal offsets and elbows.
4. **Place.** Two greedy orders, then 12 repeated passes in which previously omitted targets go first. The best pass is kept: coverage first, then cost.
5. **Fill gaps.** An omitted tag takes a free candidate, or one blocking tag is moved if both can be kept.
6. **Group missing tags.** Remaining tags are placed as columns or rows beside their bundle, and neighbouring tags may move with them. Every zone and side is tried. A change is kept only if more tags are placed, or the same number at a lower cost.
7. **Validate.** A separate pass rebuilds the geometry from the output and checks it.

Placement constraints are exact and cheap to check with geometry code, so code decides what is valid and no model call is needed per drawing.

## Where a language model is used

The solver makes no model or network calls, so its token usage and API cost are zero. With the network blocked it gives the same placements as in `results/`.

Claude is used in three optional steps: an agent that tries to place missing tags, classification of the atlas patterns, and weight proposals. The first two send the atlas PDF, pictures of drawing regions and element ids to the Claude API and require permission from BES. `main.py` asks for it before sending; `agent.py` and `atlas_extractor.py` need the `--authorized` flag. Code checks every answer, and the agent keeps the best placement if a call fails.

The weight proposals send no BES data: Claude sees only weights and totals measured on synthetic drawings. `python main.py --no-claude` keeps everything local.

### Agent

The agent starts from a finished result and tries to place the tags that are still missing. The model chooses the next step itself: it lists the problems, looks at pictures of a region, moves or stacks tags, undoes a change, and decides when to stop. Code limits it: invalid or worse changes are rejected, the best state is always kept, and `--max-steps` (40) and `--max-usd` (1.0) end the run. The budget is checked after each step, so the last request can exceed it slightly. Every call, result and cost is saved in `*.agent.json`.

It uses the same tools as the last step of the solver, so the fair question is what it adds to the 498 tags already placed on 02. On 03 nothing is missing.

**Live runs, 18 December 2026:**

| 02, starting from 498 tags | Tags | Tool calls | Time | Cost |
|---|---:|---:|---:|---:|
| Claude Sonnet 5.5 | 503 | 80 | 107 s | $0.25 |
| Claude Opus 5.5, run 1 | 502 | 55 | 155 s | $0.53 |
| Claude Opus 5.5, run 2 | 503 | 90 | 158 s | $0.40 |
| Claude Opus 5.5, run 3 | 503 | 82 | 151 s | $0.50 |
| Same tools, no model: each missing tag alone, four sides | 503 | 181 | 44 s | $0 |
| Same, then also with neighbouring tags | 508 | 442 | 177 s | $0 |

| New tags | Sonnet 5.5 | Opus, run 1 | Opus, run 2 | Opus, run 3 | No model, 508 tags |
|---|---:|---:|---:|---:|---:|
| Tags added | 5 | 4 | 5 | 5 | 17, and 7 existing ones dropped |
| Mean length of their leaders, mm | 45.1 | 28.8 | 40.7 | 38.8 | 43.8 |
| Existing tags moved | 0 | 7 | 0 | 0 | 20 |

- No run has validator errors. For comparison, the mean leader of the 498 starting tags is 16.4 mm.
- **A plain loop reaches the same number for free and then goes further.** On this drawing the agent is not worth its cost with either model.
- **Sonnet and Opus runs 2 and 3 all stopped at 503.** Each tried all 48 missing tags and finished by itself, after 31, 26 and 24 steps. Sonnet and Opus run 2 placed the same five tags; run 3 placed four of them and one other. Most rejected calls returned "no free column", so the limit is free space rather than the model.
- Opus run 1 worked differently: it regrouped existing tags to make room and placed one tag by looking at the picture. It was stopped by the 40-step limit and did not try 8 of the missing tags. The 7 tags it moved now have leaders of 16.4 mm on average instead of 11.2 mm.
- The Opus runs differ from each other as much as from Sonnet, so these runs do not rank the models.

`python agent_control.py data/02_snapshot.zip results/02_result.json` repeats the two rows without a model.

The agent sends pictures of the drawing and element ids to the Claude API, so it needs permission from BES.

### Atlas extraction

`atlas_extractor.py` sends the atlas PDF to Claude once and asks it to classify each pattern: defect or preference, and which check applies. The expected answers are not in the prompt. The response is scored against the reviewed catalogue in `rules.json`, and the report keeps tokens, time and cost.

**Live runs, 18 December 2026:**

| | Sonnet 5.5 | Opus 5.5, three runs |
|---|---:|---:|
| Same type as the atlas (defect or preference) | 32 of 32 | 32 of 32 each time |
| Same check as the reviewed catalogue | 28 of 32 | 28, 28 and 29 of 32 |
| Time | 14 s | 25 to 26 s |
| Cost | $0.15 | $0.32 each |

The type is printed on every atlas page. The check is a choice from 15 options made by a reviewer. The three Opus runs differ in one answer, P09. All answers that differ from the catalogue fit the atlas page:

| Pattern | Catalogue | Sonnet | Opus | What the atlas page shows |
|---|---|---|---|---|
| P04 | `anchor` | `locality` | `locality` | category "Locality"; leaders 87 mm against 29 mm |
| P09 | `anchor` | `locality` | `locality` twice, `anchor` once | category "Anchors"; leaders 59 mm against 20 mm |
| P26 | `locality` | same | `geometry_contacts` | category "Locality"; 3 leaders touching geometry |
| P27 | `geometry_contacts` | `leader_collision` | same | 3 leader intersections and 2 leaders touching geometry |
| P28 | `geometry_contacts` | `leader_collision` | same | 2 leader intersections and 2 leaders touching geometry |
| P30 | `geometry_contacts` | same | `body_geometry` | 2 tags on the model and 2 leaders touching geometry |

Several pages show more than one problem, but only one answer is allowed. Every run disagrees with the catalogue on P04, so that entry is the weakest. The catalogue and the score were not changed after the runs.

The script uses the official `anthropic` SDK with a JSON schema for the answer. The default model is `claude-sonnet-5-5`; `--model` changes it.

An earlier version let Claude choose a repair action for each omitted tag. Before any live call, every action was tried for the 32 inspected targets on 02: the best possible choice placed no more tags than a fixed rule (458 in both cases on that version). The model step was removed for that reason. The separate heuristic mode has now been removed; built-in gap filling remains.

### Weight proposals

```sh
python weights.py
```

Claude proposes weights of the score, and code decides whether they are used:

1. `synthetic.py` generates six crowded drawings with bundles of parallel pipes and solid blocks, 325 tags in total. They contain no BES data.
2. In each of three rounds Claude sees the tested weights with their results and proposes four new sets.
3. Code checks the answer: exactly four numbers, each inside its allowed range. A wrong set is skipped. An unusable answer or an API error stops the search.
4. Every set is measured on the synthetic drawings without the last solver step. If none is better than the current weights, nothing changes.
5. The best set is then used for a full calculation of 02 and 03 on this machine. It is kept only if it places more tags, or the same number with fewer contacts. Otherwise the current result stays.

The output goes to `results_weights/`; `results/` is never changed. The whole run takes 7 to 16 minutes, depending on the computer. `--random` uses random sets instead of Claude and needs no key.

**Live run, 18 December 2026,** Sonnet 5.5, 425 s, $0.016. The same step was also run with random sets. Each tried 12 sets:

| | Current weights | Best set from Claude | Best random set |
|---|---:|---:|---:|
| Contact / anchor shift / diagonal / elbow | 12 / 0.12 / 2 / 1 | 8 / 0.05 / 1 / 0.5 | 10.98 / 0.45 / 7.21 / 0.12 |
| Synthetic drawings, tags of 325 | 290 | **298** | **298** |
| Drawing 02, tags of 546 | **498** | 494 | 495 |
| Drawing 02, mean leader, mm | 16.44 | **14.42** | 16.15 |
| Drawing 02, contacts with other geometry | **1838** | 1893 | 1984 |
| Drawing 03, contacts, all 259 tags placed | **377** | 389 | 406 |

- **The current weights were kept in both runs.** The best sets on the synthetic drawings place fewer tags on 02.
- **Claude did no better than random search.** The best result is the same, and the average is 293 tags against 292. Claude found its best set in the first round; the eight sets it proposed after seeing results placed 288 to 296. One run of each is too little to rank them.
- **Synthetic drawings are a weak guide.** 9 / 2 / 1 and 24 / 8 / 10 from the tables above also place 296 tags on them, but fewer than the current weights on 02. The check on the real drawings is necessary.

The placements of both runs are identical to `results/`, so only the reports are kept, in `live_runs/weights_claude/` and `live_runs/weights_random/`.

## Limitations

- 48 tags on 02 are omitted, mostly in dense bundles of parallel conduits.
- Most leaders on 02 still touch other geometry. The atlas treats this as a defect; the solver treats it as a cost, because forbidding it would reduce coverage. Part of the count comes from centre lines that overlap the conduits as separate elements.
- With `--fast`, 24 of the 46 bent leaders on 02 have a leg that follows another element for more than 5 mm, which makes them harder to read.
- The validator uses the same geometry library as the solver, so it is not an independent check of drafting quality.
- Results, including bent leaders, have not been opened in the supplied viewer.

## Files

`main.py` runs everything. `weights.py` is a separate step. `solve.py`, `agent.py` and `atlas_extractor.py` can also be run on their own; `--help` shows the arguments.

| File | What it does |
|---|---|
| `main.py` | one command for the whole project |
| `solve.py` | the solver: its steps in order |
| `drawing.py` | reads the snapshot, answers geometry questions |
| `candidates.py` | possible tag positions and their cost |
| `placement.py` | picks positions so that tags do not collide |
| `validation.py` | checks the finished result |
| `diagnose.py` | explains why tags were left out |
| `editor.py` | changes a finished placement: move, stack, undo, place missing tags |
| `agent.py`, `render.py` | Claude agent, its tools and the pictures it sees |
| `agent_control.py` | the same task for the agent's tools without a model |
| `weights.py`, `synthetic.py` | search for better weights with Claude or at random, and the drawings for it |
| `claude_api.py` | connection, prices and error messages for all Claude scripts |
| `atlas_scenes.py`, `atlas_test.py` | rebuild the atlas scenes and run the solver on them |
| `atlas_rules.py`, `atlas_extractor.py` | rule catalogue and its extraction with Claude |
