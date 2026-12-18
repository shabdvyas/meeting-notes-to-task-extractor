"""Meeting Notes to Task Extractor - stdlib only."""
import re
from dataclasses import dataclass, field

ACTION_VERBS = ["send", "prepare", "review", "fix", "update", "create", "schedule",
                "follow up", "share", "complete", "draft", "check", "deliver", "book"]
DEADLINE_RE = re.compile(r"by\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
                         r"tomorrow|today|eod|\d{1,2}\s+\w+)", re.I)
OWNER_RE = re.compile(r"@([A-Za-z]+)|\b([A-Z][a-z]+)\s+will\b")

@dataclass
class ActionItem:
    text: str
    owner: str = "unassigned"
    deadline: str = "no deadline"
    priority: str = "normal"

def is_action(line):
    low = line.lower()
    return any(re.search(r"\b" + re.escape(v) + r"\b", low) for v in ACTION_VERBS)

def extract_owner(line):
    m = OWNER_RE.search(line)
    if not m:
        return "unassigned"
    return m.group(1) or m.group(2)

def extract_deadline(line):
    m = DEADLINE_RE.search(line)
    return m.group(1).title() if m else "no deadline"

def priority_of(line):
    low = line.lower()
    if any(w in low for w in ("urgent", "asap", "today", "eod", "critical")):
        return "high"
    if any(w in low for w in ("when possible", "someday", "low priority")):
        return "low"
    return "normal"

def extract(notes):
    items = []
    for raw in notes.strip().splitlines():
        line = raw.strip(" -*\t")
        if len(line) < 8 or not is_action(line):
            continue
        items.append(ActionItem(line, extract_owner(line), extract_deadline(line), priority_of(line)))
    order = {"high": 0, "normal": 1, "low": 2}
    return sorted(items, key=lambda i: order[i.priority])

def by_owner(items):
    grouped = {}
    for i in items:
        grouped.setdefault(i.owner, []).append(i)
    return grouped

def demo():
    notes = """
    Weekly sync - website launch
    Shabd will prepare the pricing page draft by Friday
    @Ritik send the logo files by tomorrow, urgent
    Everyone discussed the new colour theme
    Priya will review the payment page by Monday
    Fix the mobile menu bug today, critical
    Schedule a client call by Wednesday
    Maybe update the old blog someday, low priority
    @Shabd share the demo video link by EOD
    The weather was nice today
    """
    items = extract(notes)
    print(f"Extracted {len(items)} action items:")
    for i in items:
        print(f"  [{i.priority:6s}] {i.owner:12s} due {i.deadline:12s} {i.text}")
    print("\nBy owner:")
    for owner, lst in by_owner(items).items():
        print(f"  {owner}: {len(lst)} task(s)")
    unassigned = [i for i in items if i.owner == "unassigned"]
    print(f"Unassigned (needs owner): {len(unassigned)}")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
