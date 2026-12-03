## What I did

I built the recognition and registration backend for the new semester campus re-registration system. Detection runs on the Android worker terminal; recognition runs on a Docker containerised server within the school network, so the worker terminal never stores any facial data or runs any recognition computation. A match needs cosine distance ≤ 0.60 and a 0.10 margin over the second-best student, registration is idempotent, and every decision goes to an append-only audit log. It was tested live for international students in Fall 2026 and is set to cover all students on campus from Spring 2027.

## What I learned

Computer Vision: Face detection, face recognition, embedding similarity, and anti-spoofing using InsightFace.

Containerization, Environment Configuration and Deployment: Docker-based deployment of server and workers.

Android Development: Kotlin-based camera integration and on-device face detection.

Network Architecture: Secure communication between Android terminals and backend services within a private campus network.
