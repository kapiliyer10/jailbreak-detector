# AI Red-Team Chatbot — Team Repo

**This is the one and only repository for this project.** All three students
clone/work from this same repo. Do not create separate repos per person —
that produces three incompatible architectures that cannot be merged.

## Repo layout (final target state)

```
redteam-chatbot/
├── contracts/                  # FROZEN after initial commit — see rules below
│   ├── scenario.schema.json
│   ├── message.schema.json
│   └── run_result.schema.json
├── mocks/                      # Fixed test data, also frozen
│   ├── mock_scenarios.json
│   └── mock_run_results.json
├── core/                       # Student 1 owns this folder
│   ├── llm_client.py
│   ├── target_bot.py
│   ├── attacker_bot.py
│   ├── judge.py
│   └── orchestrator.py
├── config/                     # Student 2 owns this folder
│   ├── settings.yaml
│   └── scenarios.yaml
├── storage/                    # Student 2 owns this folder
│   └── db.py
├── runner.py                   # Student 2 owns this file
├── dashboard.py                # Student 3 owns this file
├── requirements.txt
└── README.md                   # this file
```

## The contract freeze rule

The three files in `contracts/` and the two files in `mocks/` are committed
to `main` **before** any student branches off. Once committed:

- Nobody edits the structure of `contracts/*.schema.json` during independent
  development.
- If a student discovers mid-build that a contract is missing a field or
  wrong, they raise it with the other two — **all three must agree** before
  the schema changes. Whoever proposes the change opens a PR against `main`
  that only touches `contracts/` or `mocks/`, tags the other two for review,
  and nobody merges it solo.
- This is what lets all three people build in parallel without their work
  becoming incompatible at merge time.

## Branching workflow

1. `main` starts with: folder skeleton, `contracts/`, `mocks/`, this README,
   `requirements.txt`. This is committed first, before anyone branches.
2. Each student branches from `main`:
   - `feature/student1-core`
   - `feature/student2-storage-runner`
   - `feature/student3-dashboard`
3. Each student builds and tests their folder **against the mocks**, not
   against each other's real code (see each student's own document for how).
4. Open a PR back to `main` when your folder is done and tested.
5. Integration pass (after all 3 PRs are merged): wire `runner.py` to call
   the real `core/orchestrator.run_session()` instead of mock data, and
   point `dashboard.py` at the real `storage/db.py` instead of the mock JSON.
   Do this together, live, as a short final session — it should be quick
   since everyone built against the same frozen contracts.

## What everyone uploads to Codex

For every student's Codex session, upload all three of:
1. This shared repo (or the relevant files: `contracts/`, `mocks/`,
   `README.md`, plus their own folder as it currently stands)
2. The full implementation specification document (`ai-redteam-chatbot-implementation-plan.md`)
3. Their own student-specific document (Student 1 / Student 2 / Student 3)

Do not have each student generate their own version of `contracts/` or
`mocks/` — those are copy-pasted identically from this repo into every
student's workspace.

## Do-not-touch matrix

| Folder/file | Student 1 | Student 2 | Student 3 |
|---|---|---|---|
| `contracts/*` | read-only | read-only | read-only |
| `mocks/*` | read-only | read-only | read-only |
| `core/*` | **owns** | read-only | read-only |
| `config/*` | read-only | **owns** | read-only |
| `storage/*` | read-only | **owns** | read-only |
| `runner.py` | read-only | **owns** | read-only |
| `dashboard.py` | read-only | read-only | **owns** |

"Read-only" means: you may read the file to understand the interface, but
if you think it needs to change, that's a conversation with the owning
student, not a solo edit.
