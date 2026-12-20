from pathlib import Path
import json
import secrets
from hashlib import sha256
from datetime import datetime

source_dir = Path("source")
output_dir = Path("processed")
files = {
    "tested": "Official Hunters Discord™ - Dead Man's Hunt - dead-man-tested-ideas [1557376084121616476].json",
    "theorizing": "Official Hunters Discord™ - Dead Man's Hunt - dead-man-theorizing [1560338241696301076].json",
}
source_file = source_dir / files["tested"]
output_file = output_dir / files["tested"]

with open(source_file, "r", encoding="utf8") as file:
    raw_message_data = json.load(file)

processed_messages = []

random_bytes = secrets.token_bytes(16)

riddle_start_date = datetime.fromisoformat("2026-10-07T12:17:23.692-05:00")

for raw_message in raw_message_data["messages"]:
    if datetime.fromisoformat(raw_message["timestamp"]) <= riddle_start_date: continue
    processed_messages.append({
        "timestamp": raw_message["timestamp"],
        "content": raw_message["content"],
        "obf_author": sha256(random_bytes + raw_message["author"]["id"].encode()).hexdigest(),
    })

with open(output_file, "w+", encoding="utf8") as file:
    json.dump({"messages": processed_messages}, file)