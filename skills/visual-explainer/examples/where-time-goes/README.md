# Where time goes

Each figure shows where the time of one request or pipeline goes.

- [flame-graph.svg](flame-graph.svg): JSON parsing takes 40% of the CPU
- [pipeline-stages.svg](pipeline-stages.svg): Running tests on 4 machines halves the pipeline
- [swimlane-waiting.svg](swimlane-waiting.svg): The pull request spent 18.5 of its 25 hours waiting for review
- [trace-comparison.svg](trace-comparison.svg): N + 1 queries show in a trace as a staircase of identical lookups
- [trace-waterfall.svg](trace-waterfall.svg): One query takes 310 of the request's 400 ms
