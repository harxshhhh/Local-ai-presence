import json
import os
from datetime import datetime

class StateStore:
    def __init__(self, file="state.json"):
        self.file = file
        self.state = self.load()

    def load(self):
        if os.path.exists(self.file):
            return json.load(open(self.file))
        return {
            "count": 0,
            "history": []
        }

    def save(self):
        with open(self.file, "w") as f:
            json.dump(self.state, f, indent=2)

    def add(self, user, ai):
        self.state["count"] += 1
        self.state["history"].append({
            "user": user,
            "ai": ai,
            "time": datetime.now().isoformat()
        })
        self.state["history"] = self.state["history"][-10:]
        self.save()