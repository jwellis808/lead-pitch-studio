# Skills for Claude (claude.ai / desktop / mobile)

Zipped copies of skills from `.claude/skills/`, ready to upload to regular Claude.

**Upload:** claude.ai → Settings → Capabilities → Skills → Upload skill → choose the `.zip`.

| Skill | Zip | Source |
|---|---|---|
| gusten-solopreneur-framework | `gusten-solopreneur-framework.zip` | `.claude/skills/gusten-solopreneur-framework/SKILL.md` |

After editing a `SKILL.md`, rebuild its zip from `.claude/skills/`:

```bash
cd .claude/skills && zip -r ../../platforms/claude-ai/gusten-solopreneur-framework.zip gusten-solopreneur-framework
```
