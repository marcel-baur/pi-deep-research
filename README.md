# Pi Deep Research

A Pi Agent Skill for evidence-led research with a durable project-local source vault. It is inspired by Hyperresearch's useful core ideas: preserve the exact research question, retain source provenance, seek disconfirming evidence, and audit report citations.

## What it does

- Runs explicitly in Pi as `/skill:pi-deep-research <question>`
- Creates a portable `research/` vault in the project being researched
- Uses an optional root-level `PROJECT_SUMMARY.md` as baseline project context for research planning and report tailoring
- Saves captured source text with URL, publisher, date, type, retrieval time, and provenance
- Guides an evidence ledger, coverage matrix, contradiction analysis, and cited report
- Includes a dependency-free Python helper to initialize, store sources, inspect status, and lint citations

## Install

Install the tagged Git package globally:

```bash
pi install git:github.com/marcel-baur/pi-deep-research@v2.0.0
```

Use the latest published tag in place of `v1.0.0`. Add `-l` to install it for only the current project. Restart Pi or run `/reload` after installation.

For local development, load this checkout directly:

```bash
pi install "$(pwd)"
```

## Use

```text
/skill:pi-deep-research What are the trade-offs of …?
```

The skill stores research artifacts in the project root's `research/` directory. It only runs when explicitly invoked; a `PROJECT_SUMMARY.md` does not affect other Pi tasks in the project. When the skill runs and the project root contains `PROJECT_SUMMARY.md`, it reads it as project-supplied baseline context—for example, the product, domain, audience, goals, terminology, or constraints. It guides research and writing but is not external evidence and is not cited. The vault records only its path and SHA-256 hash, not its contents.

Run the included helper directly when useful:

```bash
python3 skills/pi-deep-research/scripts/research_vault.py status
python3 skills/pi-deep-research/scripts/research_vault.py lint --report research/reports/my-report.md
```

See [`skills/pi-deep-research/SKILL.md`](skills/pi-deep-research/SKILL.md) for the complete workflow and source-capture commands.

## License

MIT
