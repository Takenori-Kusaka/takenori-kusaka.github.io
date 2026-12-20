---
name: podcast-prepare
description: Automates podcast and radio episode preparation for takenori-kusaka.github.io. Use when updating the master branch, creating date-based episode branches, updating src/topic.yaml, generating episode content with python src/run.py, or compiling Marp slides to PDF.
---

# Podcast / Radio Episode Preparation Skill

This skill guides the preparation and publishing pipeline for podcast / radio episodes in `takenori-kusaka.github.io`.

## Repository Conventions & Rules

- **Base branch**: `master` (always pull the latest from `origin/master`).
- **Episode branch**: `YYYYMMDD` (e.g., `20261206` for 2026-12-06).
- **Date format in files**: `YYYY-MM-DD` (e.g., `2026-12-06`).
- **Audio file**: `audio/YYYYMMDDm.mp3` (e.g., `audio/20261206m.mp3`).
- **Shell**: PowerShell syntax on Windows (`git checkout master; git pull origin master`).

---

## Standard Workflow

### Step 1: Branch & Topic Setup

Ensure `master` is up to date and create the branch for the episode:

```powershell
git checkout master; git pull origin master
git checkout -b <YYYYMMDD>
```

Update `src/topic.yaml`:
- Set `date: YYYY-MM-DD`.
- Add news URLs under `topics:`.

```yaml
date: 2026-12-06
topics:
  - https://example.com/article1
  - https://example.com/article2
```

*Note: Bundled script `scripts/prepare_episode.ps1` automates Step 1.*
```powershell
powershell -ExecutionPolicy Bypass -File <skill_path>/scripts/prepare_episode.ps1 -Date "YYYY-MM-DD"
```

### Step 2: Content Generation

Run the generator script with Anthropic API configured (`ANTHROPIC_API_KEY`):

```powershell
python src/run.py
```

- If you need a fresh fetch without using intermediate cache, use `python src/run.py --no-cache`.
- To inspect single article extraction beforehand: `python src/article_extractor.py <URL>`.

**Artifacts Generated**:
1. `doc/YYYY-MM-DD-topic.md`: Marp presentation slide Markdown.
2. `_posts/YYYY-MM-DD-<num>.md`: Jekyll podcast post with audio player and episode description.
3. `youtube/YYYY-MM-DD-topic.md`: YouTube video description text.

### Step 3: Marp Slide PDF Compilation

Compile the Marp markdown into a presentation PDF using the custom theme `thema/myformat.css`:

```powershell
npx --yes @marp-team/marp-cli --theme-set thema/myformat.css --pdf doc/YYYY-MM-DD-topic.md --allow-local-files
```

*Note: Bundled script `scripts/compile_slide.ps1` automates Step 3.*
```powershell
powershell -ExecutionPolicy Bypass -File <skill_path>/scripts/compile_slide.ps1 -Date "YYYY-MM-DD"
```

### Step 4: Post-Recording Follow-up

1. Place the recording audio file into `audio/YYYYMMDDm.mp3`.
2. Verify `_posts/YYYY-MM-DD-<num>.md` metadata matches the episode details.
3. Stage and commit changes:
   ```powershell
   git add _posts/ doc/ youtube/ audio/ src/topic.yaml
   git commit -m "Add new episode <num> ..."
   ```
4. Push to remote and open a Pull Request against `master`.
