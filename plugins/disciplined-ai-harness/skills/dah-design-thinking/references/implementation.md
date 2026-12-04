# Implementation space: methods 7-9

## 7 Hi-fi prototypes
- Build a working system on real data along the riskiest path: functional, not polished.
- Define comparison criteria before building, such as task time, error rate, or adoption signals.
- Build work goes through RPI (`dah-rpi` skill) with the PRD; DT tracks learning, RPI tracks code.

## 8 User testing
- Real users, real settings, realistic tasks. Observe before asking.
- Ask progressively: what happened, why, what would you change.
- Rate findings by severity (blocker, major, minor) and frequency. Feed fixes back as IN atoms.

## 9 Iteration at scale
- Instrument outcomes tied to BO and SM metrics and review them on a fixed cadence.
- Prioritize by metric impact and evidence; retire features that do not move metrics.
- Each cycle: hypothesis, change, measure, decide (`DEC-###`).

## Anti-patterns
Over-engineered builds; testing a single path; ideal-conditions-only tests; metrics nobody acts on.
