from flask import Flask, render_template, request, redirect, url_for, flash
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

# Repository abstraction so we can unit test without Firestore
class TaskRepo:
    def list_tasks(self) -> List[Dict[str, Any]]: raise NotImplementedError
    def add_task(self, task: Dict[str, Any]) -> str: raise NotImplementedError
    def toggle_complete(self, task_id: str) -> None: raise NotImplementedError
    def delete_task(self, task_id: str) -> None: raise NotImplementedError

class FirestoreRepo(TaskRepo):
    def __init__(self):
        from google.cloud import firestore
        self.db = firestore.Client()
        self.col = self.db.collection("tasks")

    def _doc_to_task(self, doc):
        data = doc.to_dict()
        data["id"] = doc.id
        return data

    def list_tasks(self):
        return [self._doc_to_task(d) for d in self.col.order_by("due").stream()]

    def add_task(self, task):
        doc = self.col.add(task)[1]
        return doc.id

    def toggle_complete(self, task_id):
        doc = self.col.document(task_id)
        snap = doc.get()
        if snap.exists:
            done = bool(snap.to_dict().get("done"))
            doc.update({"done": not done})

    def delete_task(self, task_id):
        self.col.document(task_id).delete()

class InMemoryRepo(TaskRepo):
    def __init__(self):
        self.data = {}
    def list_tasks(self):
        return sorted([{"id": k, **v} for k, v in self.data.items()], key=lambda x: x["due"])
    def add_task(self, task):
        k = str(len(self.data) + 1)
        self.data[k] = task
        return k
    def toggle_complete(self, task_id):
        if task_id in self.data:
            self.data[task_id]["done"] = not self.data[task_id].get("done", False)
    def delete_task(self, task_id):
        self.data.pop(task_id, None)

def create_app(repo: Optional[TaskRepo] = None):
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "dev")
    app.repo = repo or FirestoreRepo()

    @app.route("/")
    def index():
        tasks = app.repo.list_tasks()
        return render_template("index.html", tasks=tasks)

    @app.post("/task")
    def add_task():
        try:
            title = request.form["title"].strip()
            course = request.form.get("course","").strip()
            due = request.form.get("due","").strip()
            priority = request.form.get("priority","Medium")
            note = request.form.get("note","").strip()
            due_dt = datetime.fromisoformat(due) if due else None
            task = {
                "title": title,
                "course": course,
                "due": due_dt,
                "priority": priority,
                "note": note,
                "done": False,
                "created": datetime.utcnow(),
            }
            app.repo.add_task(task)
            flash("Task added", "success")
        except Exception as e:
            flash(f"Error: {e}", "error")
        return redirect(url_for("index"))

    @app.post("/task/<task_id>/toggle")
    def toggle(task_id):
        app.repo.toggle_complete(task_id)
        return redirect(url_for("index"))

    @app.post("/task/<task_id>/delete")
    def delete(task_id):
        app.repo.delete_task(task_id)
        flash("Task deleted", "success")
        return redirect(url_for("index"))

    return app

# app = create_app()
# from main import InMemoryRepo
# app = create_app(repo=InMemoryRepo())
app = create_app(repo=InMemoryRepo())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
