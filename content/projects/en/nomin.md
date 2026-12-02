## What I did

I built the backend and retrieval pipeline for NOMIN, a NotebookLM-style assistant for coursework. Course files are parsed, chunked and embedded into a vector index; answers are drawn from passages retrieved across several files at once, so each one can be traced to a slide or a page. Progress and rewards are computed on the server, never by the client. It reached the finals of HIT's first AI Innovation Competition.

## What I learned

Retrieval quality set the ceiling. Early answers were fluent and wrong, and no prompt fixed that — better chunk boundaries and a similarity floor that lets the system refuse did. Moving reward computation to the server also showed how quickly a client-trusted leaderboard ends up measuring JavaScript rather than learning.
