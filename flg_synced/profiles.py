import json
import os
import tempfile
from pathlib import Path

DEFAULT = {
    "name": "FLG Default",
    "mappings": {
        "up": "scroll_up",
        "down": "scroll_down",
        "left": "scroll_left",
        "right": "scroll_right",
        "button": "select"
    },
    "templates": []
}


class ProfileStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.profile = self.load()

    def load(self):
        if not self.path.exists():
            self.profile = json.loads(json.dumps(DEFAULT))
            self.save()
            return self.profile

        try:
            data = json.loads(self.path.read_text())
            if not isinstance(data, dict):
                raise ValueError("Invalid profile")
            data.setdefault("name", "FLG Default")
            data.setdefault("mappings", {})
            data.setdefault("templates", [])
            return data
        except (ValueError, OSError):
            self.profile = json.loads(json.dumps(DEFAULT))
            self.save()
            return self.profile

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp = tempfile.mkstemp(dir=str(self.path.parent))
        try:
            with os.fdopen(fd, "w") as f:
                json.dump(self.profile, f, indent=2)
                f.write("\n")
            os.replace(temp, self.path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)

    def update(self, changes):
        if not isinstance(changes, dict):
            raise ValueError("Profile update must be an object")

        if "name" in changes:
            name = str(changes["name"]).strip()
            if not name or len(name) > 80:
                raise ValueError("Invalid profile name")
            self.profile["name"] = name

        mappings = changes.get("mappings", {})
        if not isinstance(mappings, dict):
            raise ValueError("Mappings must be an object")

        for key, value in mappings.items():
            if key not in ("up", "down", "left", "right", "button"):
                raise ValueError("Unknown gesture mapping")
            value = str(value).strip()
            if not value or len(value) > 80:
                raise ValueError("Invalid command")
            self.profile["mappings"][key] = value

        self.save()
        return self.profile

    def add_template(self, name, action, path):
        if not name or len(name) > 48:
            raise ValueError("Invalid gesture name")
        if action not in (
            "scroll_up", "scroll_down", "scroll_left",
            "scroll_right", "select"
        ):
            raise ValueError("Unsupported action")

        self.profile["templates"] = [
            t for t in self.profile["templates"]
            if t.get("name") != name
        ]
        self.profile["templates"].append({
            "name": name,
            "action": action,
            "path": path
        })
        self.profile["templates"] = self.profile["templates"][-100:]
        self.save()
