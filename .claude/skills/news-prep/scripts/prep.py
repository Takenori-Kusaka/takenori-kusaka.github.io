"""Track the preparation stages of a podcast episode.

  prep.py status                 show the next episode and the next stage
  prep.py new 2027-01-10         create the episode folder
  prep.py done 2027-01-10 pick   mark a stage as finished
  prep.py check-card 2027-01-10  check the length of card.md

Notes live outside this public repository: $NEWS_PREP_HOME, or
../personal/podcast next to the repository.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

STAGES = ["pick", "read", "storm", "rehearse", "review"]
LABEL = {"pick": "選ぶ", "read": "仕組みをつかむ", "storm": "ブレストで見立てを作る",
         "rehearse": "突っ込みに答え、通す", "review": "振り返る"}
DAYS_BEFORE = {"pick": 7, "read": 5, "storm": 3, "rehearse": 1, "review": 0}
MAX_ITEMS, MAX_CHARS = 7, 40


def home() -> Path:
    if os.environ.get("NEWS_PREP_HOME"):
        path = Path(os.environ["NEWS_PREP_HOME"])
    else:
        # --git-common-dir points at the main checkout even from a worktree.
        here = Path(__file__).resolve().parent
        out = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                             cwd=here, capture_output=True, text=True)
        repo = Path(out.stdout.strip()).parent if out.returncode == 0 else here.parents[3]
        path = repo.parent / "personal" / "podcast"
    missing = [n for n in ("persona.md", "partner.md", "log.md") if not (path / n).is_file()]
    if missing:
        sys.exit(f"置き場が無いか、足りない: {path} ({', '.join(missing)})")
    return path


def date(text: str) -> str:
    try:
        return dt.datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError("YYYY-MM-DD で書く")


def load(folder: Path) -> dict:
    file = folder / "state.json"
    if not file.is_file():
        sys.exit(f"回が無い: {folder.name}。先に prep.py new {folder.name}")
    return json.loads(file.read_text(encoding="utf-8"))


def next_stage(state: dict):
    return next((s for s in STAGES if s not in state["done"]), None)


def status(root: Path, today: dt.date) -> None:
    print(f"置き場: {root}")
    partner = (root / "partner.md").read_text(encoding="utf-8")
    if not re.search(r"^- 答え:[ \t]*\S", partner, re.M):
        print("相方の得意分野: 本人には未確認(推定で進める)")
    active = []
    for file in sorted((root / "episodes").glob("*/state.json")):
        state = json.loads(file.read_text(encoding="utf-8"))
        if next_stage(state):
            active.append((file.parent.name, state))
    if not active:
        print("進行中の回: なし。収録日を決めて prep.py new <YYYY-MM-DD>")
        return
    for name, state in active:
        day = dt.date.fromisoformat(name)
        left, stage = (day - today).days, next_stage(state)
        when = f"あと {left} 日" if left > 0 else "今日" if left == 0 else f"{-left} 日前に収録"
        print(f"\n収録日 {name}({when})")
        for s in STAGES:
            print(f"  [{'x' if s in state['done'] else ' '}] {s} {LABEL[s]}")
        due = day - dt.timedelta(days=DAYS_BEFORE[stage])
        print(f"次の段階: {stage} {LABEL[stage]}(目安 {due.isoformat()})")
        todo = [s for s in STAGES[:4] if s not in state["done"]]
        if left == 0 and not todo:
            print("当日: card.md だけを見る")
        elif 0 <= left < len(todo):
            print("日が足りない: 段階は飛ばさず、1 件に減らすことを勧める")
        elif left < 0 and todo:
            print("収録日を過ぎている: 日が変わったのか、本人に確かめる")


def new(root: Path, day: str) -> None:
    folder = root / "episodes" / day
    if (folder / "state.json").exists():
        sys.exit(f"既にある: {folder}")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "state.json").write_text(json.dumps({"done": {}}) + "\n", encoding="utf-8")
    print(folder)


def done(root: Path, day: str, stage: str, today: dt.date) -> None:
    folder = root / "episodes" / day
    state = load(folder)
    skipped = [s for s in STAGES[:STAGES.index(stage)] if s not in state["done"]]
    if skipped:
        sys.exit(f"前の段階が終わっていない: {', '.join(skipped)}")
    state["done"][stage] = today.isoformat()
    (folder / "state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    after = next_stage(state)
    print(f"{stage} 済み。次: {after + ' ' + LABEL[after] if after else 'なし'}")


def check_card(root: Path, day: str) -> None:
    card = root / "episodes" / day / "card.md"
    if not card.is_file():
        sys.exit(f"カードが無い: {card}")
    problems, sections = [], {}
    title = None
    for line in card.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            title = line[3:].strip()
            sections[title] = []
        elif title and re.match(r"\s*[-*] ", line):
            sections[title].append(line.strip()[2:])
        elif title and line.strip():
            problems.append(f"{title}: 箇条書きでない行がある「{line.strip()[:20]}」")
    if not sections:
        problems.append("「## 」の見出しが無い")
    for title, items in sections.items():
        if len(items) > MAX_ITEMS:
            problems.append(f"{title}: {len(items)} 項目({MAX_ITEMS} まで)")
        problems += [f"{title}: {len(i)} 字({MAX_CHARS} まで)「{i[:20]}」" for i in items if len(i) > MAX_CHARS]
        for need in ("渡す問い", "分からないこと"):
            if not any(re.match(need + r"[:：]\s*\S", i) for i in items):
                problems.append(f"{title}: 「{need}」が無い")
    print("\n".join(problems) or "指摘なし")
    sys.exit(1 if problems else 0)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("new").add_argument("date", type=date)
    d = sub.add_parser("done")
    d.add_argument("date", type=date)
    d.add_argument("stage", choices=STAGES)
    sub.add_parser("check-card").add_argument("date", type=date)
    a = p.parse_args()
    root, today = home(), dt.date.today()
    if a.cmd == "status":
        status(root, today)
    elif a.cmd == "new":
        new(root, a.date)
    elif a.cmd == "done":
        done(root, a.date, a.stage, today)
    else:
        check_card(root, a.date)


if __name__ == "__main__":
    main()
