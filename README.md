# CSE Deadline Tracker (Google App Engine + Firestore)

A minimal web app that helps CSE students track project, assignment, and seminar deadlines. Built for GAE Standard (Python 3.11) with Firestore.

## a) Requirement analysis & use-case

**Problem**: Students juggle multiple courses, projects, and seminars with different deadlines, resulting in missed submissions and last‑minute rush.

**Goals**
- Centralize deadlines in one dashboard
- Prioritize tasks (Low/Medium/High)
- Mark complete and keep audit of upcoming tasks
- Minimal friction UI

**Actors**
- Student (primary)
- (Optional) Mentor/CR (viewer)

**Use cases**
- Add a task (title, course, due, priority, note)
- View upcoming tasks
- Toggle complete
- Delete task

**Use-case diagram (Mermaid)**
```mermaid
flowchart LR
  Student -->|adds/edits| TaskManager[(Deadline Tracker)]
  Student -->|views| Dashboard
  Student -->|marks done| TaskManager
```
(Export the above as an image if your submission requires a diagram.)

## b) App design

**UI**: Single page with a form to add tasks and a table of upcoming tasks.  
**Backend**: Flask app with Repository pattern. `FirestoreRepo` for production, `InMemoryRepo` for tests.  
**Data model**
```json
{
  "title": "Mini-project Phase-1",
  "course": "CSE302",
  "due": "2025-08-31T12:30:00Z",
  "priority": "High",
  "note": "Upload to Moodle",
  "done": false,
  "created": "UTC timestamp"
}
```

## c) Development steps

1. **Create project & enable APIs**
   - Create a GCP project
   - Enable *App Engine Admin API* and *Firestore API*
   - Initialize App Engine: `gcloud app create --region=asia-south1`
2. **Clone & install**
   ```bash
   pip install -r requirements.txt
   python main.py  # local run at http://localhost:8080
   ```
3. **Set Firestore credentials** (when deploying/CI, service account auto available on GAE)
4. **Run tests**
   ```bash
   pip install pytest
   pytest -q
   ```
5. **Deploy to GAE Standard**
   ```bash
   gcloud app deploy
   gcloud app browse
   ```

## d) Testing results

- Unit tests: `tests/test_app.py` use in-memory repo for fast tests.  
- Functional check: Add task, toggle complete, delete task — all pass locally (see `pytest` output).

## e) Deployment logs (example)

```
$ gcloud app deploy
Services to deploy:

descriptor:      [/.../app.yaml]
source:          [/...]
target project:  your-gcp-project
target service:  default
target version:  20250830t1150

Beginning deployment...
╔═ Uploading 5 files to Google Cloud Storage
╟─ Uploading...
╚═ Done.
Updating service [default]...
Deployed service [default] to [https://<project-id>.<region>.r.appspot.com]
```

---

### Adapting to other problems
- **Seminar Scheduler**: rename fields to `speaker, venue, date`, add list page.
- **Peer Resource Sharing**: model `resource(title, link, tag, owner)`; add upvote or bookmark action.

