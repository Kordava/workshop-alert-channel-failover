"""Workshop Alert Channel Failover."""
import argparse
import json
import sys
from pathlib import Path



def run(data):
    """Deliver one attachment through the first available authorized simulator."""
    branch = data["branch"]
    if branch not in data["branches"]:
        raise ValueError("unknown branch")
    topic = data["branches"][branch]
    attempts, deliveries, attempted = [], [], set()
    for sender in data["senders"]:
        name = sender["id"]
        if branch not in sender["branches"] or name in attempted:
            continue
        attempted.add(name)
        if sender["quota"] < 1:
            attempts.append({"sender": name, "status": "quota_exhausted"})
            continue
        attempts.append({"sender": name, "status": "sent"})
        payload = data["notice"]
        deliveries.append({"sender": name, "topic": topic, "text": payload["text"],
                           "attachment": payload["attachment"]})
        break
    report = {"attempts": attempts, "deliveries": deliveries}
    if not deliveries:
        report["error"] = "no sender available for branch"
    return report


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
