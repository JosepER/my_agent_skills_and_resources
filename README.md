# My agent skills and resources

Claude Code skills and instructions I use for OECD work.

## Contents

| Path | What it is |
| --- | --- |
| `skills/oecd-chart-design-aesthetics/` | Visual design and wording rules for OECD-style charts (palettes, typography, gridlines, titles, sources and notes). |
| `skills/oecd-country-comparison-charts/` | Slide charts that compare two groups across countries, with a highlighted country, flags and OECD or EU averages. Includes a matplotlib script (needs the internal `oecdplots` and `oecdutils` packages). |
| `skills/oecd-writing-style/` | Drafting and proofreading English text in OECD house style (OECD Style Guide, 4th edition, 2025). |
| `skills/pydotstat/` | Using the `pydotstat` package and .Stat Suite V8 at the OECD: uploading SDMX-CSV dataflow files, comparing them with Design, Disseminate - Final and the Data Explorer, `dotstat_io`, data and structure queries. |
| `skills/python-style/` | My Python coding style (Python 3.12, a uv or venv project environment instead of the system Python, type hints, Google-style docstrings, Polars, scripts vs. notebooks). |
| `install.ps1`, `install.sh` | Scripts that copy the skills (and optionally the global CLAUDE.md and AGENTS.md) into `~/.claude/` on Windows and macOS/Linux. |
| `claude-md/CLAUDE.md` | My global Claude Code instructions (language-agnostic coding guidelines, with a pointer to `python-style`, and how to use Task Hub). Kept in a subfolder so it doesn't act as this repo's own project instructions. |
| `claude-md/AGENTS.md` | Rules for any coding agent on installing uv and running Python only in a project environment. `CLAUDE.md` imports it, so the two must stay in the same folder. |

Each skill follows the standard layout: a `SKILL.md` with `name` and
`description` frontmatter, plus optional `references/` files that the skill
loads when needed and `scripts/` with code to reuse.

## Installing

Skills go in `~/.claude/skills/<skill-name>/`. The install scripts sync every
skill in this repo there and leave any other installed skills alone. Run them
again after pulling to update.

Files are compared by SHA-256 hash: only new or changed files are copied, and
files no longer in the repo are removed from the installed skill. At the end
the script lists the files it updated and the ones it left as they were
because they were identical. An installed skill that is a link (see below) is
replaced by a copy.

On Windows:

```powershell
.\install.ps1                    # skills only
.\install.ps1 -IncludeClaudeMd   # also install the global CLAUDE.md and AGENTS.md
.\install.ps1 -DryRun            # show what would be updated, change nothing
```

On macOS or Linux:

```bash
bash install.sh               # skills only
bash install.sh --claude-md   # also install the global CLAUDE.md and AGENTS.md
bash install.sh --dry-run     # show what would be updated, change nothing
```

With the CLAUDE.md option, an existing `CLAUDE.md` or `AGENTS.md` in
`~/.claude/` that differs from the repo's is saved with `.bak` added to its name
before being replaced. Install it together with the skills:
it tells Claude to load `python-style`.

### Linking instead of copying

Linking the folders keeps the installed skills in sync with this repo without
re-running the script. On Windows, a directory junction works without admin
rights:

```powershell
$repo = "<path to your clone of this repo>"
foreach ($skill in "oecd-chart-design-aesthetics", "oecd-writing-style", "python-style") {
    cmd /c mklink /J "$env:USERPROFILE\.claude\skills\$skill" "$repo\skills\$skill"
}
```

For the global instructions, copy the two files into place:

```powershell
Copy-Item "$repo\claude-md\*.md" "$env:USERPROFILE\.claude\"
```

## Adding a skill

Add a folder under `skills/` containing a `SKILL.md`. If a skill arrives as a
packaged `.skill` file, unzip it into `skills/` rather than committing the
`.skill` file itself.
