---
name: llm-wiki
description: Query, brief, and safely capture project decisions, lessons, and knowledge in guseoh/llm-wiki (Markdown + incremental SQLite FTS5 + MCP).
---

# LLM Wiki V3 Agent Skill

Use this skill when working on existing user projects (`pawcycle`, `csforge`, `dark-todo`, `devpedia`, `backend-learning`, `backend-systems-lab`, `logistics-learning`, `agentlab`, `llm-wiki`, `shared`) and needing past decisions, rejected alternatives, failure lessons, or recording durable new outcomes.

## 1. Fast Retrieval (Token-Budgeted First)

Prefer structured tools over loading the full 78 KB `Wiki/index.md`:

1. **If `llm-wiki` MCP is connected**:
   - Start with `wiki_context(project="...", question="...", budget=4000)` for a compact briefing.
   - Use `wiki_search(query="...", project="...", scope="records|journal|history|all", exclude_superseded=true)` for targeted lookup.
   - Use `wiki_get(record_id="...")` to inspect the Markdown body, `sources`, and `superseded_by`. Long bodies are paged: pass `section="..."` (from `outline`) or `offset=next_offset`.
   - Use `wiki_relations(record_id="...", relation="supersedes", depth=3)` to trace replacement chains.
2. **If using CLI directly** (in `{{LLM_WIKI_PATH}}`):
   - Entry router (< 5 KB): read `Wiki/indexes/README.md` → `Wiki/indexes/<project>.md`
   - Briefing: `python scripts/wiki_query.py context <project> --budget 4000`
   - Search: `python scripts/wiki_query.py search "<query>" --project <project> --scope records --json`
   - Relations: `python scripts/wiki_query.py relations <ID> --relation supersedes --depth 3`

### When the first search is weak

A search is weak when it returns nothing, or when no hit's title or snippet addresses the question.

1. Search **once more** with different words: synonyms, the other language (Korean ↔ English technical terms), or only the 2–3 key nouns. Drop the `project` filter if the record may live in `shared` or another project.
2. If records still do not answer, try `scope="all"` to include journal and history. Those hits are `unverified`; cite them as such.
3. If nothing fits, say that no record was found and list the queries you tried. Do not fill the gap by guessing or by stretching an unrelated record.

A `keyword search only (FTS5)` notice means semantic search did not run, and the reason follows it. Synonyms are not matched in that state, so do step 1 before concluding that a record does not exist. To find records missing from the embedding store, run `python scripts/wiki_index.py check` or `wiki_lint`.

Always distinguish `status` (`accepted` vs `superseded` vs `proposed`), `evidence_level`, `updated_at`, and merged code vs live production verification.

## 2. Safe Authoring & Post-Work Capture Prompt

0. **Proactive end-of-task capture check**: After completing a substantive task (architecture/design decision, rejected alternative, bug root-cause/lesson, or policy change — skip trivial Q&A, greetings, or typo fixes), append a concise 2–3 line `Wiki 기록 후보` block at the end of the reply (type, project, 1-line summary, and any `wiki_similar` match) and ask whether to open a review PR in `guseoh/llm-wiki`. Never write or commit without user confirmation.
1. Check `Wiki/capture-policy.md` (`full` / `design-only` / `manual`). Never write private chats, secrets, tokens, or personal local paths (`C:\Users\<name>\...`).
2. Before creating a record, check duplicates/supersession and allocate a collision-free ID:
   ```bash
   python scripts/wiki_capture.py similar "<title>" --project <project>
   python scripts/wiki_capture.py next-id <PREFIX> --remote-prs
   python scripts/wiki_capture.py scaffold --type decision --project <project> --prefix <PREFIX> --title "<title>" --dry-run
   ```
3. After editing records, regenerate routing indexes and run all checks before opening a review PR:
   ```bash
   python scripts/wiki_build_index.py
   python scripts/wiki_validate.py
   python scripts/wiki_index.py build
   python scripts/wiki_query.py evaluate --engine fts5
   python -m unittest discover -s scripts -p 'test_wiki_*.py' -v
   ```
4. Submit changes as a small review PR branched off latest `main`. Never auto-merge or force-push.
