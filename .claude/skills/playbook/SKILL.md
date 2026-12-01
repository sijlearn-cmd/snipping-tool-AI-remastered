---
name: playbook
description: Loads Sij's AI project playbook from the private repo sijlearn-cmd/ai-project-playbook. Use at the start of every session in this repo, and whenever planning work, doing or finishing a task card, asking what to do next or what can run in parallel, asking for recommendations or what to learn, or when the user says "update my playbook".
---

# Playbook pointer

This project follows the owner's playbook. The real instructions live in another repo, so they stay
the same across projects and grow in one place.

1. If `/home/user/ai-project-playbook/playbook/SKILL.md` doesn't exist yet:
   - attach the repo `sijlearn-cmd/ai-project-playbook` (add_repo; use access "push", because lessons
     get saved back to it)
   - clone it: `git clone --depth 1 https://github.com/sijlearn-cmd/ai-project-playbook /home/user/ai-project-playbook`
   - If it is already there, run `git -C /home/user/ai-project-playbook pull --ff-only` once per session.
2. Read `/home/user/ai-project-playbook/playbook/SKILL.md` and follow it. Read its reference files
   only when it says to.
3. If the repo can't be attached or cloned, say so in one line and carry on with this repo's CLAUDE.md.

Don't copy playbook files into this repo. Edits to the playbook go to the playbook repo as a PR.
