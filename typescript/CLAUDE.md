# TypeScript — Agent Guidelines

## Setup

```bash
cd typescript
npm install
```

Tests run on [Vitest](https://vitest.dev/). Config lives in `vite.config.ts`;
path aliases are mirrored in `tsconfig.json`.

## Workflow per problem

1. The problem stub is in `practice_problems/problem_NN_<name>.ts` — **do not edit it**.
2. Copy the stub to `practice_problem_answers/` and implement it there:

   ```bash
   cp practice_problems/problem_01_geofence_alert_engine.ts \
      practice_problem_answers/cw_answer_01_geofence_alert_engine.ts
   ```

3. Run tests against your answer via `run_tests.sh` from the repo root:

   ```bash
   ./run_tests.sh \
     -f typescript/practice_problem_answers/cw_answer_01_geofence_alert_engine.ts \
     -c npm run test:01
   ```

   Or directly from `typescript/` with the env var:

   ```bash
   cd typescript
   PRACTICE_ANSWER=cw_answer_01_geofence_alert_engine npm run test:01
   ```

   Watch mode:

   ```bash
   PRACTICE_ANSWER=cw_answer_01_geofence_alert_engine npm test
   ```

### How the answer redirect works

Test files always import the stub through the `@problems/` alias:

```typescript
import { CareTeamManager } from "@problems/problem_07_care_team_assignments";
```

When `PRACTICE_ANSWER` is set, `vite.config.ts` adds an exact-match alias that
redirects `@problems/problem_NN_<name>` to
`practice_problem_answers/$PRACTICE_ANSWER.ts`. The answer filename must contain
a segment matching `NN_<name>` (e.g. `cw_answer_07_care_team_assignments.ts`).
No files are copied or modified, and test files never need to change.

Running against the stubs (no answer) should fail every test with
"Not implemented". This is the expected baseline.

## Test commands

| Command | Problem |
|---|---|
| `npm run test:01` | Problem 01 — Geofence Alert Engine |
| `npm run test:02` | Problem 02 — Tiered API Rate Limiter |
| `npm run test:03` | Problem 03 — Permission Manager (RBAC) |
| `npm run test:04` | Problem 04 — Biomarker Alert Monitor |
| `npm run test:05` | Problem 05 — Medication Titration Tracker |
| `npm run test:06` | Problem 06 — Lab Cadence Compliance Monitor |
| `npm run test:07` | Problem 07 — Care Team Assignment Manager |
| `npm run test:08` | Problem 08 — Patient Enrollment Pipeline |
| `npm run test:09` | Problem 09 — Multi-Source Incident Aggregator |
| `npm run test:10` | Problem 10 — Responder Dispatch Manager |
| `npm run test:11` | Problem 11 — Sensor Coverage Tracker |
| `npm run test:12` | Problem 12 — Contract Expiration Alert Scheduler |
| `npm run test:13` | Problem 13 — Contract Lifecycle State Machine |
| `npm run test:14` | Problem 14 — Contract Amendment Manager |
| `npm run test:15` | Problem 15 — Tic-Tac-Toe Engine |

Prefix with `PRACTICE_ANSWER=cw_answer_NN_<name>` to test your implementation.

---

## Adding a new problem

1. Stub: `practice_problems/problem_NN_<name>.ts`
2. Tests: `tests/test_problem_NN_<name>.spec.ts`, importing from
   `@problems/problem_NN_<name>` (never a relative path, or the answer redirect
   won't apply).
3. Add a `test:NN` script to `package.json` and a row to the table above.
4. Add an entry to the `PROBLEMS` array in the repo-root `data.js`
   (see the root `CLAUDE.md`).

---

## Problem design rules

### Parts must be self-contained
- Tests for Part N must only call methods/functions defined in Parts 1–N.
- Never verify a Part 1 result using a Part 2 helper.

### Methods must compose
Design later-part methods to **call** earlier-part methods rather than duplicating
logic. If a Part 1 method returns a value a Part 3 method also needs, it should call
the Part 1 method — not re-implement the same check.

### Class-based or function-based
Most problems use a single class with all state in instance properties
initialised in the constructor (no `static` fields — they bleed between tests).
Some problems (e.g. 01, 02, 06) are function-based: exported pure functions that
take and return a state object created by a factory such as `makeTracker()`.
Either way, the candidate chooses internal data structures; the public
interface is what matters.

### Stub header
Each stub opens with a doc comment containing CONTEXT, a per-part summary of
the methods/signatures, and a worked example.

### Stubs use `throw new Error("Not implemented")`
Every stub method throws. Running tests against the stub → all tests fail.
Running tests against a correct implementation → all tests pass.

---

## Test writing rules

### Use `beforeEach` fixtures, never inline construction
```typescript
// BAD
it("does something", () => {
  const mgr = new CareTeamManager();
  // ...
});

// GOOD
describe("Part 1", () => {
  let mgr: CareTeamManager;
  beforeEach(() => { mgr = new CareTeamManager(); });
  it("does something", () => { ... });
});
```

### Pre-seeded fixtures for Parts 2+
Create a separate `beforeEach` block for Parts 2 and 3 that builds a realistic
pre-seeded instance, so candidates don't need to re-set-up data in every test.

### Cross-part independence
A Part 1 test must never fail because Part 2 is not implemented. If a Part 1
assertion requires a method from Part 2, move that method to Part 1.
