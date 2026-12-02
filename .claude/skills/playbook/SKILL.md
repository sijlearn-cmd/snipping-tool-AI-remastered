---
name: playbook
description: Loads Sij's AI project playbook from the private repo sijlearn-cmd/ai-project-playbook. Use at the start of every session in this repo, and whenever planning work, doing or finishing a task card, asking what to do next or what can run in parallel, asking for recommendations or what to learn, or when the user says "update my playbook".
---

# Playbook pointer (v2)

This project follows the owner's playbook. The real instructions live in another repo, so they stay
the same across projects and grow in one place.

1. **Find the clone.** A SessionStart hook (`.claude/hooks/fetch-playbook.sh`) normally pre-clones it
   with retries. Use the first folder that has `playbook/SKILL.md`: `$HOME/ai-project-playbook`,
   then `/home/user/ai-project-playbook` (the path older sessions used).
   - Not found: attach `sijlearn-cmd/ai-project-playbook` with **read** access (add_repo), then
     `git clone --depth 1 https://github.com/sijlearn-cmd/ai-project-playbook "$HOME/ai-project-playbook"`.
     Ask for push access only when saving a lesson (the playbook's `references/improve.md`).
2. **Pick the version.** If this project's CLAUDE.md has a `Playbook pin:` line (a commit SHA), use it;
   otherwise use `main`. Run `git -C <folder> fetch --depth 1 origin <SHA or main>`, then
   `git -C <folder> checkout -q FETCH_HEAD`. Once per session is enough.
3. **If GitHub refuses** (HTTP 429 or a network error): wait 5 s, then 15 s, then 45 s, each plus a
   random 0–5 s, or the `Retry-After` time if one is given. Stop after 3 tries.
4. Read `<folder>/playbook/SKILL.md` and follow it. Read its reference files only when it says to.
5. If the playbook can't be attached, cloned or updated, say so in one line and carry on with this
   repo's CLAUDE.md.

Don't copy playbook files into this repo, except the templates the playbook tells you to copy.
Edits to the playbook go to the playbook repo as a PR.
