## What I did

I built the recognition and registration backend for semester re-registration. Detection runs on the Android terminal in Kotlin; recognition, anti-spoofing and roster matching run only on a GPU server in Docker, so the terminal never stores a face template. A match needs cosine distance ≤ 0.60 and a 0.10 margin over the second-best student, registration is idempotent, and every decision goes to an append-only audit log. It went live for international students in Fall 2026 and covers every student from Spring 2027.

## What I learned

A nearest-neighbour match without a margin is a coin flip between two similar faces — the threshold alone does not fix that, the margin does. I also learned that idempotency is a data-model problem: deduplicating at the HTTP layer fails the moment a request times out after the database write, so the natural key on (student, semester) belongs in the schema.
