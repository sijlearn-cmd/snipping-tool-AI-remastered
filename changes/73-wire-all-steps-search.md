## Changelog
- **All-steps sensitive-data search now works:** "Find sensitive data on all steps" checks every step, Next step › selects the step in the list, and Redact all selected adds one black mark set per step (one undo step each) with a single autosave.

## Learning
Wiring is its own job (card 73)
A feature can be built but unplugged: `RedactionFlow` needed its steps and a listener from outside. A small `redaction_wiring.py` plugs them in, so the already-long `step_flow.py` does not grow.
