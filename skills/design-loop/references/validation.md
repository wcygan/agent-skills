# What would show that the design works?

Choose evidence that could reveal a failure in the actual task. A wireframe
can expose a confusing choice. A prototype can demonstrate recovery with
sample data. A claim about saved work requires checking the resulting state
in the implementation.

| Question | Possible check |
| --- | --- |
| Can someone finish? | Follow the path with representative data and inspect the result. |
| Did removing a step help? | Compare the decisions, context, and recovery options available along each path. |
| Can someone recover? | Interrupt a submission or trigger an error and see what input survives. |
| Can someone operate the controls? | Try keyboard navigation, accessible names, focus after transitions, and touch targets where relevant. |
| Does the layout hold up? | Try realistic content where space is tight, including long text, zoom, narrow widths, or an on-screen keyboard. Check contrast, reading order, and action visibility. |
| Is the language doing useful work? | See what a reader would lose without a label or hint. Preserve names, constraints, consequences, and recovery guidance. |
| Will related screens still work? | Check consumers of shared components, styles, and state. A regression test can protect fragile behavior. |

Recheck affected behavior after a fix. Explain what the evidence covers,
including simulations, failures, and any unavailable environment.

Inspection can reveal likely friction. Claims about actual comprehension,
speed, satisfaction, or conversion need evidence from people or usage.
Obtain permission before recruiting or messaging anyone on the user's behalf.
