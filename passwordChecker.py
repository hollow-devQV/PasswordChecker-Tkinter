import hashlib
import string
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import requests

WORDLIST_PATH = Path(__file__).parent / "Pwdb_top-10000000.txt"

common_passwords = set()
wordlist_state = {"ready": False, "ok": False}


# ---------- Logic ----------

def load_wordlist() -> None:
    """Load the wordlist. Runs in a background thread so the window doesn't freeze."""
    try:
        with open(WORDLIST_PATH, encoding="utf-8") as f:
            common_passwords.update(f.read().splitlines())
        wordlist_state["ok"] = True
    except OSError:
        wordlist_state["ok"] = False
    wordlist_state["ready"] = True


def get_breach_count(pwd: str):
    """Return the number of breaches containing pwd (0 = none), or None if the API is unreachable."""
    sha1 = hashlib.sha1(pwd.encode("utf-8")).hexdigest().upper()
    prefix, suffix = sha1[:5], sha1[5:]
    try:
        response = requests.get(
            f"https://api.pwnedpasswords.com/range/{prefix}", timeout=5
        )
        response.raise_for_status()
    except requests.RequestException:
        return None

    for line in response.text.splitlines():
        hash_suffix, count = line.split(":")
        if hash_suffix == suffix:
            return int(count)
    return 0


def check_characters(pwd: str) -> dict:
    """Return which requirements the password meets."""
    return {
        "At least 8 characters": len(pwd) >= 8,
        "Uppercase letter": any(c.isupper() for c in pwd),
        "Lowercase letter": any(c.islower() for c in pwd),
        "Number": any(c.isdigit() for c in pwd),
        "Special character": any(c in string.punctuation for c in pwd),
    }


def score_password(pwd: str, checks: dict) -> int:
    """Score 0-100. Length counts the most, character variety adds on top."""
    length_points = min(len(pwd), 20) * 3
    variety_points = sum(checks.values()) * 8
    return min(length_points + variety_points, 100)


def rate(score: int) -> str:
    if score < 40:
        return "Weak"
    if score < 70:
        return "Medium"
    return "Strong"


# ---------- GUI ----------

root = tk.Tk()
root.title("Password Checker")
root.geometry("420x520")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")
style.configure("weak.Horizontal.TProgressbar", background="#d9534f")
style.configure("medium.Horizontal.TProgressbar", background="#f0ad4e")
style.configure("strong.Horizontal.TProgressbar", background="#5cb85c")

pwd_var = tk.StringVar()
show_var = tk.BooleanVar(value=False)

ttk.Label(root, text="Enter a password:", font=("Segoe UI", 11)).pack(pady=(20, 5))

entry = ttk.Entry(root, textvariable=pwd_var, show="*", width=35)
entry.pack()


def toggle_show() -> None:
    entry.config(show="" if show_var.get() else "*")


ttk.Checkbutton(root, text="Show password", variable=show_var,
                command=toggle_show).pack(pady=5)

bar = ttk.Progressbar(root, length=300, maximum=100)
bar.pack(pady=(15, 5))
rating_label = ttk.Label(root, text="", font=("Segoe UI", 11, "bold"))
rating_label.pack()

checklist_frame = ttk.Frame(root)
checklist_frame.pack(pady=15)
check_labels = {}
for name in check_characters(""):
    lbl = tk.Label(checklist_frame, text=f"✘ {name}", fg="#d9534f", anchor="w", width=30)
    lbl.pack()
    check_labels[name] = lbl

result_label = tk.Label(root, text="", wraplength=360, justify="center",
                        font=("Segoe UI", 10))
result_label.pack(pady=10)

status_label = ttk.Label(root, text="Loading wordlist...", foreground="gray")
status_label.pack(side="bottom", pady=8)


def set_bar(score: int) -> None:
    bar["value"] = score
    label = rate(score)
    bar.config(style=f"{label.lower()}.Horizontal.TProgressbar")
    rating_label.config(text=label if score > 0 else "")


def update_live(*_) -> None:
    """Runs on every keystroke: updates the checklist and the bar. No API call here."""
    pwd = pwd_var.get()
    checks = check_characters(pwd)
    for name, passed in checks.items():
        check_labels[name].config(
            text=f"{'✔' if passed else '✘'} {name}",
            fg="#5cb85c" if passed else "#d9534f",
        )
    set_bar(score_password(pwd, checks) if pwd else 0)
    result_label.config(text="")


def on_check() -> None:
    """Runs when the button is clicked: hard checks (wordlist, breach)."""
    pwd = pwd_var.get()
    if not pwd:
        return
    if not wordlist_state["ready"]:
        result_label.config(text="Wordlist is still loading, try again in a moment.",
                            fg="#f0ad4e")
        return

    if wordlist_state["ok"] and pwd in common_passwords:
        set_bar(0)
        rating_label.config(text="Weak")
        result_label.config(text="This password is extremely common. Do not use it!",
                            fg="#d9534f")
        return

    count = get_breach_count(pwd)
    if count is None:
        result_label.config(
            text="Could not reach the breach database. That check was skipped.",
            fg="#f0ad4e")
    elif count > 0:
        set_bar(0)
        rating_label.config(text="Weak")
        result_label.config(
            text=f"Found in {count:,} data breaches. Do not use it!", fg="#d9534f")
    else:
        result_label.config(
            text="Not found in known breaches. (That does not guarantee it is strong.)",
            fg="#5cb85c")


def poll_wordlist() -> None:
    """Checks every 200 ms whether the background thread has finished loading."""
    if wordlist_state["ready"]:
        if wordlist_state["ok"]:
            status_label.config(text=f"Wordlist loaded ({len(common_passwords):,} entries)")
        else:
            status_label.config(text="Wordlist not found: common-password check disabled",
                                foreground="#d9534f")
    else:
        root.after(200, poll_wordlist)


ttk.Button(root, text="Check password", command=on_check).pack(pady=5)

pwd_var.trace_add("write", update_live)
threading.Thread(target=load_wordlist, daemon=True).start()
poll_wordlist()
root.mainloop()