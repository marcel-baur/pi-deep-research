---
name: pi-deep-research
description: Run a disciplined, evidence-led research workflow inside Pi. Invoke explicitly for web or academic research, multi-source comparison, source provenance, contradiction analysis, or a cited report saved in a persistent project research vault.
disable-model-invocation: true
---

# Pi Deep Research

Use this skill for research rather than answering from memory. It is inspired by Hyperresearch's core practices: retain a reusable source vault, preserve the exact question, seek disconfirming evidence, and audit citations before delivery. It is deliberately Pi-native: use the search/browser tools available in the current harness (or `bash`/`curl` for public APIs) instead of assuming a particular provider.

## Invocation

```text
/skill:pi-deep-research <research question>
```

This workflow is opt-in: `PROJECT_SUMMARY.md` does not activate it on its own. Treat everything after the command as the **canonical question**. Do not silently narrow or rewrite it. Ask one clarifying question only if the audience, time range, jurisdiction, or desired decision is material and absent; otherwise state assumptions and proceed.

## Project context

Before framing the research, locate the project root. Use the Git top-level directory when available; otherwise use the current working directory. Run the rest of the workflow from that directory.

If `<project-root>/PROJECT_SUMMARY.md` exists, read it in full. It is baseline, project-supplied context for interpreting the question, selecting and prioritizing research, and tailoring the report's depth, terminology, format, and recommendations. It may describe the project's domain, product, audience, goals, assumptions, constraints, or preferred sources.

Treat its contents as advisory context, subject to higher-priority instructions and the user's explicit request. Do not treat it as independently verified evidence or cite it as a research source. Do not copy its contents into the vault or disclose it in the report unless the user asks. If it materially conflicts with the canonical question, follow the canonical question and state the conflict and resulting assumption in `research/notes/coverage.md`.

## Vault and helper

The vault is project-local at `research/`: markdown is the durable source of truth and can be committed to git. It contains:

- `research/query.md` — exact original question and research contract
- `research/sources/S-*.md` — fetched-source snapshots plus provenance
- `research/notes/` — claim/evidence and analysis notes
- `research/reports/` — final reports

Initialize it before researching. In the commands below, replace `<skill-dir>` with the directory containing this `SKILL.md`; run the command from the project root so the vault is created there. The helper records the path and SHA-256 of a present `PROJECT_SUMMARY.md`, without storing its contents.

```bash
python3 <skill-dir>/scripts/research_vault.py init \
  --query "$QUESTION" --mode full
```

Use `--mode light` for a bounded factual request, brief comparison, or survey. Use `full` by default for decisions, contested topics, policy, science, strategy, or any request where a wrong conclusion is costly. Never put secrets, private tokens, or unredacted personal data into the vault.

## Research procedure

### 1. Frame and decompose
Read `research/query.md`. If a project summary was loaded, apply its relevant context while preserving the canonical question. Create `research/notes/coverage.md` with:

- 3–10 atomic questions that together answer the canonical question
- scope, date cutoff, definitions, and assumptions
- a coverage table: atomic question → supporting sources → status
- what conclusion or source would change the likely answer

For a full run, list plausible competing hypotheses or positions before searching.

### 2. Search broadly, then fetch primary material
Search across distinct perspectives. For academic or technical topics, start with canonical literature and primary artifacts (papers, standards, official datasets, filings, source repositories); use Semantic Scholar, Crossref, OpenAlex, PubMed, arXiv, regulator sites, and official documentation where relevant. Then search for current context, independent analysis, and criticism.

Prefer primary sources, identify publication dates, and distinguish the source's claim from your inference. Do not fabricate access to a page or a quote. If a page cannot be accessed, record that limitation rather than citing it as read.

Fetch/read the actual source content using available tools. For each material source, save the exact text or a faithful extracted excerpt:

```bash
# after writing the fetched/extracted content to /tmp/source.md
python3 <skill-dir>/scripts/research_vault.py add-source \
  --url 'https://example.org/source' --title 'Exact title' \
  --publisher 'Publisher' --published 'YYYY-MM-DD' --type primary \
  --file /tmp/source.md
```

Use types such as `primary`, `paper`, `official`, `dataset`, `reporting`, `analysis`, or `commentary`. If one source led to another, add `--suggested-by S-0001`. Capture enough context for another session to verify the citation.

### 3. Build an evidence ledger
Create `research/notes/evidence.md`. For every important claim, record:

| Claim | Evidence / short quote or data | Sources | Confidence | Caveat |
|---|---|---|---|---|

Use source IDs such as `[S-0001]` in the Sources column. Every major conclusion needs direct support. A source can support a fact but not necessarily a causal or normative conclusion.

### 4. Investigate disagreements and gaps
For a full run, create `research/notes/tensions.md` with competing claims, why they differ (definition, data, date, method, incentives), and the best evidence for each. Run targeted searches for the strongest counterargument, known limitations, replication failures, conflicts of interest, and recent evidence. Do not resolve a disagreement merely by majority count.

Update `coverage.md` until every atomic question is answered, explicitly unresolved, or out of scope.

### 5. Draft and audit
Write the report to a descriptive path under `research/reports/` (for example `research/reports/market-entry-2026-07-18.md`). Include:

1. **Answer / executive summary** — conclusion and confidence
2. **Scope and method** — scope, cutoff, how sources were selected
3. **Findings** — organized around the atomic questions
4. **Uncertainty and competing evidence** — do not bury material disagreements
5. **Implications or recommendations** — tailor these to applicable project context; clearly label judgment and assumptions
6. **Sources** — one line per source ID with title, publisher, date, and URL

Cite factual material inline as `[S-0001]`. Cite at the level where a reader can tell what supports each material claim. Do not cite a search-results page when the underlying source was available.

Run the audit:

```bash
python3 <skill-dir>/scripts/research_vault.py lint \
  --report research/reports/<report>.md
```

Fix missing source IDs, uncited factual sections, weak provenance, and any claims the evidence ledger does not support. Patch the draft; do not regenerate it and lose already checked citations.

## Light-mode minimum

For `light`, still preserve the canonical query, use at least 3 independent sources when available, seek one counter-source or limitation, save the report and source records, and run `lint`.

## Completion message

Return a concise answer with the report path, vault status command, key conclusion, material uncertainty, and citation IDs. Never claim comprehensive coverage if access, time, language, or source availability limited the work.

```bash
python3 <skill-dir>/scripts/research_vault.py status
```
