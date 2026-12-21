# Agent Skills

Describe the result you want. A short request is enough. Name a toolkit
if you want a particular one to lead.

| Start with | Try asking | Browse |
| --- | --- | --- |
| [`$accomplish`](skills/accomplish/SKILL.md) | “Get our first repair workshop ready. I’ll approve the room before we book.” | [Execution specialists](#execution-specialists) |
| [`$investigate`](skills/investigate/SKILL.md) | “Did longer hours actually bring in more people?” | [Research specialists](#research-specialists) |
| [`$decide`](skills/decide/SKILL.md) | “Is a second workshop worth the cost?” | [Decision specialists](#decision-specialists) |
| [`$create`](skills/create/SKILL.md) | “Write an invitation that makes first-time visitors feel welcome.” | [Creative specialists](#creative-specialists) |
| [`$learn`](skills/learn/SKILL.md) | “Coach me until I can handle an unexpected question about our fees.” | [Learning specialists](#learning-specialists) |
| [`$engineer`](skills/engineer/SKILL.md) | “Fix duplicate registrations when someone retries a signup.” | [Engineering specialists](#engineering-specialists) |
| [`$present`](skills/present/SKILL.md) | “Turn these notes into directions visitors can follow from the train.” | [Presentation specialists](#presentation-specialists) |

Each toolkit can work directly, use its own specialists or enlist any
other toolkit. One lead stays responsible for the outcome.
Give it the goal and any limits that matter. Leave the approach open.

> `$accomplish` Find a room for 24 people under $400 including fees.
> Book Cedar if it fits and give me the confirmation number.

Here `$investigate` can check a listing against the venue’s current offer.
`$decide` can compare options. Only one agent places the approved booking.
If the reply disappears, `$accomplish` checks the actual reservation
before retrying. Asking which venue to pick would stop at a recommendation.

Work stays in the conversation by default. Existing permissions apply
to every helper. A request to check again later can use a scheduling
tool when available. The agent should verify the schedule or say if it
couldn’t arrange the check.

Codex can select the seven toolkits and five [other skills](#skills-selected-by-context)
from the request. Call any specialist by name or let its toolkit choose
it. The other 90 skills stay out of automatic selection in Codex. Other
clients can use the same skill files and apply their own discovery rules.

Use `$action-plan` for a practical sequence of actions. The bundled
`@Plan` skill runs a planning interview.

## Execution specialists

| Skill | Try asking |
| --- | --- |
| [`$action-plan`](skills/action-plan/SKILL.md) | “How can we open in six weeks if the permit takes four?” |
| [`$prioritize`](skills/prioritize/SKILL.md) | “What should we finish before the volunteers arrive?” |
| [`$coordinate`](skills/coordinate/SKILL.md) | “Fit the speakers, captioner and room change into one schedule.” |
| [`$prepare`](skills/prepare/SKILL.md) | “Would this application pass the intake desk as it stands?” |
| [`$source`](skills/source/SKILL.md) | “Find three venues that can seat 40 within our all-in budget.” |
| [`$negotiate`](skills/negotiate/SKILL.md) | “Can we trade a weekday booking for a lower price? Draft an offer.” |
| [`$unblock`](skills/unblock/SKILL.md) | “The only van fell through. How else can we get the tables there?” |
| [`$follow-up`](skills/follow-up/SKILL.md) | “Has the printer replied? Draft a short note if we still need one.” |
| [`$contingency`](skills/contingency/SKILL.md) | “When would we switch to the rain location, and who needs to know?” |
| [`$confirm`](skills/confirm/SKILL.md) | “The payment page timed out. Find out whether the order went through.” |
| [`$retrospective`](skills/retrospective/SKILL.md) | “What explains the long queue and what should we change next time?” |

## Research specialists

| Skill | Try asking |
| --- | --- |
| [`$deep-research`](skills/deep-research/SKILL.md) | “What does the evidence say about keeping libraries open later?” |
| [`$fact-check`](skills/fact-check/SKILL.md) | “Does this study support the headline about school attendance?” |
| [`$trace-source`](skills/trace-source/SKILL.md) | “Find the first published count behind this widely quoted figure.” |
| [`$triangulate`](skills/triangulate/SKILL.md) | “Which accounts of the outage are independent of one another?” |
| [`$reconcile`](skills/reconcile/SKILL.md) | “Why do two official reports give different totals for the same month?” |
| [`$hypothesize`](skills/hypothesize/SKILL.md) | “What else could explain why registrations rose but attendance fell?” |
| [`$experiment`](skills/experiment/SKILL.md) | “How could we tell whether the reminder time affected turnout?” |
| [`$survey`](skills/survey/SKILL.md) | “Map the main approaches to preserving old recordings.” |
| [`$timeline`](skills/timeline/SKILL.md) | “Reconstruct when the notice was issued, received and acted on.” |
| [`$unknowns`](skills/unknowns/SKILL.md) | “What do we still need to know before relying on this estimate?” |

## Decision specialists

| Skill | Try asking |
| --- | --- |
| [`$reframe`](skills/reframe/SKILL.md) | “Do we need a larger room or a different way to handle arrivals?” |
| [`$first-principles`](skills/first-principles/SKILL.md) | “What actually limits how many repairs we can finish in a day?” |
| [`$alternatives`](skills/alternatives/SKILL.md) | “What choices lie outside renewing the lease or closing the studio?” |
| [`$tradeoffs`](skills/tradeoffs/SKILL.md) | “Compare the venues given our priorities for access, cost and travel.” |
| [`$steelman`](skills/steelman/SKILL.md) | “Make the strongest case for staying with our current supplier.” |
| [`$premortem`](skills/premortem/SKILL.md) | “Imagine the launch failed. Which warning signs did we overlook?” |
| [`$forecast`](skills/forecast/SKILL.md) | “How likely are we to fill 50 seats by Friday?” |
| [`$sensitivity`](skills/sensitivity/SKILL.md) | “How far would turnout have to fall before we would lose money?” |
| [`$second-order`](skills/second-order/SKILL.md) | “How might people change their behavior if we introduce a deposit?” |
| [`$reversibility`](skills/reversibility/SKILL.md) | “Can we try this idea before committing to a year?” |
| [`$decision-record`](skills/decision-record/SKILL.md) | “Capture why we chose this site and what would make us reconsider.” |

## Creative specialists

| Skill | Try asking |
| --- | --- |
| [`$brainstorm`](skills/brainstorm/SKILL.md) | “Find very different ways to celebrate the library’s anniversary.” |
| [`$combine`](skills/combine/SKILL.md) | “What could a walking tour borrow from a radio play?” |
| [`$creative-constraints`](skills/creative-constraints/SKILL.md) | “Tell this story using only the objects left on a kitchen table.” |
| [`$concept`](skills/concept/SKILL.md) | “Turn the idea of a neighborhood sound archive into a series.” |
| [`$name`](skills/name/SKILL.md) | “Find a name for a repair club that people can remember after hearing it once.” |
| [`$write`](skills/write/SKILL.md) | “Write the opening essay for our first issue.” |
| [`$edit`](skills/edit/SKILL.md) | “Tighten the middle of this essay while keeping its humor.” |
| [`$voice`](skills/voice/SKILL.md) | “Use my letters to make this speech sound more like me.” |
| [`$story`](skills/story/SKILL.md) | “Turn this account of a missed train into a short story.” |
| [`$persuade`](skills/persuade/SKILL.md) | “Make the case for later hours to a board worried about staffing.” |
| [`$correspond`](skills/correspond/SKILL.md) | “Draft a warm reply declining the invitation.” |
| [`$pitch`](skills/pitch/SKILL.md) | “Give me a one-minute pitch for a local sponsor.” |
| [`$rehearse`](skills/rehearse/SKILL.md) | “Play a skeptical sponsor so I can practice the conversation.” |
| [`$creative-critique`](skills/creative-critique/SKILL.md) | “Where does this story lose its tension, and what could restore it?” |

## Learning specialists

| Skill | Try asking |
| --- | --- |
| [`$diagnose`](skills/diagnose/SKILL.md) | “What misunderstanding explains these three mistakes?” |
| [`$curriculum`](skills/curriculum/SKILL.md) | “Help me learn enough Spanish to handle an apartment viewing.” |
| [`$socratic-tutor`](skills/socratic-tutor/SKILL.md) | “Help me figure out when a retry is safe. Ask one question at a time and give me a hint if I get stuck.” |
| [`$distill`](skills/distill/SKILL.md) | “Build an interactive article that lets me predict when smoothing will lag.” |
| [`$analogy`](skills/analogy/SKILL.md) | “Explain a queue using something familiar and show where the comparison breaks.” |
| [`$worked-example`](skills/worked-example/SKILL.md) | “Walk me through one complete example of estimating demand.” |
| [`$practice`](skills/practice/SKILL.md) | “Give me short exercises on spotting hidden assumptions.” |
| [`$quiz`](skills/quiz/SKILL.md) | “Check what I remember about confidence intervals.” |
| [`$teach-back`](skills/teach-back/SKILL.md) | “Listen to my explanation of opportunity cost and find the gaps.” |
| [`$transfer`](skills/transfer/SKILL.md) | “Can I recognize this problem when it appears in a new setting?” |
| [`$retention`](skills/retention/SKILL.md) | “Help me revisit the material I keep forgetting.” |

## Engineering specialists

| Skill | When to use it |
| --- | --- |
| [`$rediscover`](skills/rediscover/SKILL.md) | Revisit what people need and try a fundamentally different solution. |
| [`$subtract`](skills/subtract/SKILL.md) | Test whether an entire layer can disappear while its guarantees hold. |
| [`$clean-room`](skills/clean-room/SKILL.md) | Build a compatible replacement from observed behavior and approved specifications. |
| [`$tournament`](skills/tournament/SKILL.md) | Compare independent implementations against the same requirements. |
| [`$speed-limit`](skills/speed-limit/SKILL.md) | Find how fast a workload can run and test designs tailored to each platform. |
| [`$oracle`](skills/oracle/SKILL.md) | Build an independent reference for correct results. |
| [`$contract`](skills/contract/SKILL.md) | Check a consumer against real producer behavior across supported versions. |
| [`$simulate`](skills/simulate/SKILL.md) | Vary the order of events, failures, and retries, then replay a failing sequence. |
| [`$counterexample`](skills/counterexample/SKILL.md) | Find a reproducible input or sequence that disproves a claim. |
| [`$isolate`](skills/isolate/SKILL.md) | Reduce a failure to the smallest experiment that explains its cause. |
| [`$mutate`](skills/mutate/SKILL.md) | Introduce a plausible fault in isolation and prove the usual checks catch it. |
| [`$constrain`](skills/constrain/SKILL.md) | Design away an invalid choice while preserving legitimate uses. |
| [`$impact`](skills/impact/SKILL.md) | Find the fastest checks that reliably catch regressions in a change. |
| [`$shift-left`](skills/shift-left/SKILL.md) | Turn a correction into a way to prevent or catch the same mistake earlier. |
| [`$cutover`](skills/cutover/SKILL.md) | Rehearse switching implementations and recovering from failure. |
| [`$eval`](skills/eval/SKILL.md) | Compare how fresh agents perform the same tasks with and without a change. |

## Presentation specialists

Try two examples with fictional source material. Change the time spent on
the cover in the [interactive publishing schedule](skills/present/examples/field-guide.html)
to see when the release slips. Use the [garden sign](skills/present/examples/gardens.svg)
to decide if you can reach the orchard in twelve minutes today.

### Visual thinking

| Skill | Try asking |
| --- | --- |
| [`$visualize`](skills/visualize/SKILL.md) | “Turn this paragraph into a visual that helps a visitor choose a route.” |
| [`$diagram`](skills/diagram/SKILL.md) | “Show which approvals can happen in parallel and where they must meet.” |
| [`$illustrate`](skills/illustrate/SKILL.md) | “Draw a cutaway so I can see how the latch catches.” |
| [`$data-visualization`](skills/data-visualization/SKILL.md) | “Show how attendance grew while the share of seats filled fell.” |
| [`$interactive`](skills/interactive/SKILL.md) | “Let me vary how long the cover takes and see when the book ships late.” |

### Design and aesthetics

| Skill | Try asking |
| --- | --- |
| [`$moodboard`](skills/moodboard/SKILL.md) | “Show me three different visual directions for a neighborhood paper.” |
| [`$art-direction`](skills/art-direction/SKILL.md) | “Give the paper a recognizable identity across the cover, website and posters.” |
| [`$design-system`](skills/design-system/SKILL.md) | “Turn these screens into reusable components and show them on a new page.” |
| [`$web-design`](skills/web-design/SKILL.md) | “Build a workshop page where people can compare classes and register on a phone.” |
| [`$typography`](skills/typography/SKILL.md) | “Make long dish names and their prices easy to match on this menu.” |
| [`$design-critique`](skills/design-critique/SKILL.md) | “What would you change first about this poster? Show me the difference.” |

### Storytelling and publishing

| Skill | Try asking |
| --- | --- |
| [`$storyboard`](skills/storyboard/SKILL.md) | “Sketch the key frames of a short film about a missed train.” |
| [`$slides`](skills/slides/SKILL.md) | “Build an editable deck for my ten-minute talk to the board.” |
| [`$editorial-design`](skills/editorial-design/SKILL.md) | “Lay out this report so readers can find the evidence for each claim.” |
| [`$infographic`](skills/infographic/SKILL.md) | “Tell the whole season's story in one graphic we can print and share.” |
| [`$adapt`](skills/adapt/SKILL.md) | “Turn this closure notice into a station sign and an email to commuters.” |

### Comprehension and review

| Skill | Try asking |
| --- | --- |
| [`$reader-test`](skills/reader-test/SKILL.md) | “Can someone who has never seen this sign find the right platform?” |
| [`$visual-audit`](skills/visual-audit/SKILL.md) | “Check the exported guide for misleading scales, clipped labels and accessibility problems.” |
| [`$simplify`](skills/simplify/SKILL.md) | “Make this price list easier to follow without losing the exceptions.” |

## Skills selected by context

These five also work on their own. `$learn` can call on `$distill` and
`$socratic-tutor` for specific teaching tasks.

| Skill | Try asking |
| --- | --- |
| [`$distill`](skills/distill/SKILL.md) | “Write an interactive article that lets me predict when smoothing will lag.” [Try the example](skills/distill/examples/exponential-moving-averages.html). |
| [`$freehand`](skills/freehand/SKILL.md) | “Rewrite this prompt so the agent can find a better approach.” |
| [`$github`](skills/github/SKILL.md) | “Draft a PR that lets a reviewer judge whether the retry fix works.” |
| [`$socratic-tutor`](skills/socratic-tutor/SKILL.md) | “Guide me through this proof one question at a time.” |
| [`$statechart`](skills/statechart/SKILL.md) | “Model this workflow in TLA+ and check whether a retry can revive a cancelled job.” |

## Catalog maintenance

Run `just skills` to list packages and `just check` to verify the checkout.
The [toolkit trials](experiments/toolkits.md) check whether agents choose
the right skill and whether the result improves. The [simulated workshop
desk](experiments/venue/README.md) tests a lost booking reply, a price
change and a requested follow-up without touching a real account.

The [December 2026 archive](archive/2026-12-20/README.md) has the eight
retired skills, their tools, and recovery instructions.

The [trial scores](experiments/public-skills.json) and [probes](experiments/public_probes/)
cover the [original catalog](https://github.com/wcygan/agent-skills/tree/d0ea9ff05491b51692dcd9d4f4c6ebb5daaa8f6f/skills).
Run `python3 experiments/score_public.py` to reproduce those historical decisions.
