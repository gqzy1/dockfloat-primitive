# DockFloat

How many bikes must be waiting before the first dispatch? A closing balance can hide a shortage halfway through a shift. DockFloat reconstructs every station's feasible opening range from ordered dispatch notes.

## Replay a shift

Call `replay("demo1", payload)`. Pass this object as a JSON string.

```json
{
  "docks": {
    "Hill": 6,
    "Port": 5
  },
  "moves": [
    "Three bikes arrived at Port from Hill.",
    "Port sent five bikes back to Hill."
  ]
}
```

Hill needs at least three bikes to send the first load. Port needs two of its own before receiving three. At capacity five, Port must start with exactly two. Hill can start with three or four, so the fleet range is five to six.

## Derivation

Each validator independently reads the notes and must reproduce every ordered origin, destination and integer amount. The contract rejects unknown docks, self-transfers, nonpositive amounts and null rows. The model never supplies the fleet bounds.

For each dock let D be cumulative arrivals minus departures, including the initial zero. Opening stock x must satisfy 0 ≤ x + D ≤ capacity at every step. The tight bounds are −min(D) and capacity − max(D). Peak and trough indices identify the earliest binding steps, with zero for the opening state. Empty intervals yield feasible=false and a per-dock extra_slots deficit. When every interval is nonempty their endpoints add because each move conserves bikes.

Use 2–10 docks with unique ASCII letter names up to 20 characters, counts and capacities from 1 to 10000 and 1–16 atomic movements. The calculation excludes travel time, rider traffic and bikes in transit.

## Records

Deploy contract.py without constructor arguments. Each sender can write once per case-sensitive ASCII alphanumeric ref (1–32 characters). Read `get(owner, ref)` with the sender's address (case-insensitive). Missing records return an empty string. Successful records contain input, consensus rows and result as JSON. Use a fresh ref for a revision. Payloads are limited to 4096 characters and each note to 180.

All inputs are public. Validators compare independent model interpretations of supplied text. Shared errors or hostile instructions can still produce incorrect rows. Inspect the stored rows before relying on the calculation. Disagreement can prevent a successful write.

Run `python3 test.py` with the standard library. The mock supplies model responses and exercises disagreement, malformed data and sender isolation. An independent simulator checks all starting inventories across 1,024 two-dock scenarios.

## Stable Studionet (61999)

[Contract 0xfF56964797Df81159204985cD3Cb4855A9776919](https://explorer-studio.genlayer.com/address/0xfF56964797Df81159204985cD3Cb4855A9776919) · [Deployment](https://explorer-studio.genlayer.com/tx/0xf46ae3655a693ab194c620f2c060217f7bdfab3232bab2e747573ec5878a1401) · [Example write](https://explorer-studio.genlayer.com/tx/0xf0ee50a3c9ffa93c823387dfb7eb192d65805da6f71381aadfa9fea99a46dcdc)

Both transactions finalized with SUCCESS and MAJORITY_AGREE. The [network record](network.json) includes individual votes, the SHA-256 digest of the deployed source and the decoded response. Idle entries do not count as agreement.

To reproduce the read in Studio, call `get("0x974dEb123b5Dd049eA01DC97a1B121283E009654", "demo1")`. Compare the parsed JSON with `readback.decoded`. This is a public example. Use a different sender or a fresh reference to run another case.
