"""
CyberSec Study Tool
A flashcard + quiz app for cybersecurity degree students.
Run: python main.py
"""

import json
import os
import random
import sys
from pathlib import Path
from datetime import datetime

from questions import QUESTIONS

# Enable ANSI colors on Windows
if os.name == "nt":
    os.system("")

# ── Colors ────────────────────────────────────────────────────────────────────
R    = "\033[91m"   # Red
G    = "\033[92m"   # Green
Y    = "\033[93m"   # Yellow
B    = "\033[94m"   # Blue
M    = "\033[95m"   # Magenta
C    = "\033[96m"   # Cyan
W    = "\033[97m"   # Bright White
DIM  = "\033[2m"
BOLD = "\033[1m"
X    = "\033[0m"    # Reset

PROGRESS_FILE = Path(__file__).parent / "progress.json"

# ── Progress persistence ───────────────────────────────────────────────────────
def load_progress():
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {"sessions": [], "correct_ids": [], "wrong_ids": []}

def save_progress(data):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ── Helpers ───────────────────────────────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")

def pause(msg="Press Enter to continue..."):
    input(f"\n{DIM}{msg}{X}")

def get_categories():
    cats = {}
    for q in QUESTIONS:
        cats[q["category"]] = cats.get(q["category"], 0) + 1
    return cats

def filter_questions(category):
    if category == "All":
        return QUESTIONS.copy()
    return [q for q in QUESTIONS if q["category"] == category]

def print_banner():
    print(f"""
{C}{BOLD}╔══════════════════════════════════════════════╗
║       🛡  CyberSec Study Tool  v1.0  🛡       ║
╚══════════════════════════════════════════════╝{X}""")

def print_stat_bar(correct, total):
    if total == 0:
        return
    pct = correct / total
    filled = int(pct * 30)
    bar = f"{G}{'█' * filled}{DIM}{'░' * (30 - filled)}{X}"
    color = G if pct >= 0.7 else Y if pct >= 0.4 else R
    print(f"\n  Score: {bar} {color}{BOLD}{correct}/{total} ({pct:.0%}){X}")

# ── Category picker ───────────────────────────────────────────────────────────
def pick_category():
    cats = get_categories()
    cat_list = ["All"] + sorted(cats.keys())
    print(f"\n{BOLD}Choose a category:{X}\n")
    for i, cat in enumerate(cat_list):
        count = len(QUESTIONS) if cat == "All" else cats[cat]
        tag = f"{DIM}({count} questions){X}"
        print(f"  {Y}[{i}]{X} {cat} {tag}")
    print()
    while True:
        raw = input(f"{C}Category number: {X}").strip()
        if raw.isdigit() and 0 <= int(raw) < len(cat_list):
            return cat_list[int(raw)]
        print(f"{R}  Invalid — enter a number from the list.{X}")

# ── Mode: Flashcards ──────────────────────────────────────────────────────────
def flashcard_mode(questions):
    clear()
    print(f"{C}{BOLD}── Flashcard Mode ──{X}")
    print(f"{DIM}Press Enter to reveal the answer. Type 'q' to quit.{X}\n")

    random.shuffle(questions)
    seen, correct_count = 0, 0

    for i, q in enumerate(questions, 1):
        print(f"\n{BOLD}{Y}[{i}/{len(questions)}] {q['category']}{X}")
        print(f"\n  {W}{q['question']}{X}\n")

        raw = input(f"{DIM}  (Enter to reveal / q to quit) {X}").strip().lower()
        if raw == "q":
            break

        print(f"\n{G}  Answer:{X}")
        print(f"  {q['answer']}\n")

        rating = input(f"  Did you get it?  {G}[y]{X} Yes  {R}[n]{X} No  → ").strip().lower()
        if rating == "y":
            correct_count += 1
            print(f"  {G}✓ Nice work!{X}")
        else:
            print(f"  {R}✗ Keep at it — repetition builds mastery.{X}")
        seen += 1
        print(f"  {DIM}{'─' * 50}{X}")

    print_stat_bar(correct_count, seen)
    pause()
    return correct_count, seen

# ── Mode: Multiple Choice Quiz ────────────────────────────────────────────────
def quiz_mode(questions):
    clear()
    print(f"{C}{BOLD}── Quiz Mode ──{X}")
    print(f"{DIM}Choose the correct answer. Type 'q' to quit.{X}\n")

    random.shuffle(questions)
    correct_count, total = 0, 0

    for i, q in enumerate(questions, 1):
        choices = q["choices"][:]
        correct_text = choices[q["correct"]]

        # Shuffle choices and track new correct index
        random.shuffle(choices)
        correct_idx = choices.index(correct_text)

        print(f"\n{BOLD}{Y}[{i}/{len(questions)}] {q['category']}{X}")
        print(f"\n  {W}{q['question']}{X}\n")

        labels = ["A", "B", "C", "D"]
        for j, choice in enumerate(choices):
            print(f"    {C}{labels[j]}.{X} {choice}")

        print()
        answer = input(f"  {C}Your answer (A/B/C/D or q to quit): {X}").strip().upper()
        if answer == "Q":
            break

        if answer in labels:
            chosen_idx = labels.index(answer)
            if chosen_idx == correct_idx:
                correct_count += 1
                print(f"\n  {G}{BOLD}✓ Correct!{X}")
            else:
                print(f"\n  {R}{BOLD}✗ Wrong.{X}")
                print(f"  Correct answer: {G}{labels[correct_idx]}. {correct_text}{X}")

            print(f"\n  {DIM}Explanation: {q['answer']}{X}")
        else:
            print(f"  {R}Invalid input — skipping.{X}")

        total += 1
        print(f"  {DIM}{'─' * 50}{X}")
        pause("  Enter to continue...")

    print_stat_bar(correct_count, total)
    pause()
    return correct_count, total

# ── Mode: Weak Spots ──────────────────────────────────────────────────────────
def weak_spots_mode(questions, progress):
    wrong_ids = set(progress.get("wrong_ids", []))
    weak = [q for q in questions if q["id"] in wrong_ids]
    if not weak:
        print(f"\n{G}No weak spots recorded yet — complete some quizzes first!{X}")
        pause()
        return 0, 0
    print(f"\n{Y}Reviewing {len(weak)} previously missed question(s)...{X}")
    pause()
    return quiz_mode(weak)

# ── Mode: Stats ───────────────────────────────────────────────────────────────
def show_stats(progress):
    clear()
    print(f"{C}{BOLD}── Your Progress ──{X}\n")
    sessions = progress.get("sessions", [])
    if not sessions:
        print(f"  {DIM}No sessions recorded yet.{X}")
        pause()
        return

    total_q   = sum(s["total"] for s in sessions)
    total_c   = sum(s["correct"] for s in sessions)
    print(f"  Sessions completed : {BOLD}{len(sessions)}{X}")
    print(f"  Questions answered : {BOLD}{total_q}{X}")
    print(f"  Overall accuracy   :", end="")
    print_stat_bar(total_c, total_q)

    print(f"\n  {BOLD}Last 5 sessions:{X}")
    for s in sessions[-5:][::-1]:
        date = s.get("date", "?")
        pct  = s["correct"] / max(s["total"], 1)
        col  = G if pct >= 0.7 else Y if pct >= 0.4 else R
        print(f"    {DIM}{date}{X}  {s['mode']:12}  {col}{s['correct']}/{s['total']} ({pct:.0%}){X}")

    cats = get_categories()
    wrong_ids = set(progress.get("wrong_ids", []))
    wrong_by_cat = {}
    for q in QUESTIONS:
        if q["id"] in wrong_ids:
            wrong_by_cat[q["category"]] = wrong_by_cat.get(q["category"], 0) + 1

    if wrong_by_cat:
        print(f"\n  {BOLD}Weakest categories:{X}")
        for cat, cnt in sorted(wrong_by_cat.items(), key=lambda x: -x[1])[:5]:
            print(f"    {R}✗{X} {cat}: {cnt} mistake(s)")

    pause()

# ── Main menu ─────────────────────────────────────────────────────────────────
def main():
    progress = load_progress()

    while True:
        clear()
        print_banner()
        total_q = len(QUESTIONS)
        wrong   = len(progress.get("wrong_ids", []))
        sessions= len(progress.get("sessions", []))
        print(f"  {DIM}{total_q} questions across {len(get_categories())} categories  |  "
              f"{sessions} session(s) completed  |  {wrong} weak spot(s){X}\n")

        print(f"  {Y}[1]{X} Flashcard Mode   {DIM}— study at your own pace{X}")
        print(f"  {Y}[2]{X} Quiz Mode        {DIM}— multiple choice questions{X}")
        print(f"  {Y}[3]{X} Weak Spots       {DIM}— drill questions you've missed{X}")
        print(f"  {Y}[4]{X} Your Stats       {DIM}— review your progress{X}")
        print(f"  {Y}[q]{X} Quit\n")

        choice = input(f"{C}Select: {X}").strip().lower()

        if choice == "q":
            print(f"\n{G}Good luck with your studies!{X}\n")
            sys.exit(0)

        if choice not in ("1", "2", "3", "4"):
            continue

        if choice == "4":
            show_stats(progress)
            continue

        category = pick_category()
        questions = filter_questions(category)

        if choice == "1":
            correct, total = flashcard_mode(questions)
            mode = "Flashcard"
        elif choice == "2":
            correct, total = quiz_mode(questions)
            mode = "Quiz"
        elif choice == "3":
            correct, total = weak_spots_mode(questions, progress)
            mode = "Weak Spots"

        # Save session
        if total > 0:
            progress["sessions"].append({
                "date"   : datetime.now().strftime("%Y-%m-%d %H:%M"),
                "mode"   : mode,
                "category": category,
                "correct": correct,
                "total"  : total,
            })
            save_progress(progress)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{G}Bye! Keep studying!{X}\n")
