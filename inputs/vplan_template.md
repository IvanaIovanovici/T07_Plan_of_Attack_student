# Plan-row template

| Field | Meaning |
| --- | --- |
| id | `<IP>-VP-<NN>` |
| spec_refs | ids of the spec sentences the row verifies |
| requirement | the requirement in your words |
| fault_model | the bug this row is meant to catch |
| coverage_item | coverpoint/bin or cover property that proves the scenario happened |
| stimulus | knob or sequence that creates the scenario |
| observation | where the effect is visible (signal, transaction, register) |
| check | scoreboard compare or assertion that fails on the bug |
| signoff | condition for closing the row |
| waiver | reason when the row cannot be closed on this design, else null |
