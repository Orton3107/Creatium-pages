"""Подтягивает свежую версию скилла creatium-pages из репозитория в папку, где лежит этот скрипт.

Запуск (перед каждым использованием скилла):
    python3 <папка скилла>/scripts/sync_from_repo.py

- Репозиторий: https://gitea.no-code7.top/serhii/Skill-creatium-page (ветка main), папка creatium-pages/.
- Клон-кэш: ~/.cache/creatium-skill-repo (создаётся при первом запуске, дальше git fetch).
- SKILL.md: шапка локальной копии (всё до строки «# Креатиум: сборка секций и страниц») сохраняется,
  остальной текст берётся из репозитория. Остальные файлы заменяются версией из репозитория.
- Без сети или при ошибке git ничего не меняется: скрипт пишет предупреждение и выходит с кодом 0,
  чтобы работа продолжилась на текущей версии.
"""
import os
import shutil
import subprocess
import sys

REPO = "https://gitea.no-code7.top/serhii/Skill-creatium-page.git"
BRANCH = "main"
CACHE = os.path.expanduser("~/.cache/creatium-skill-repo")
BODY_MARK = "# Креатиум: сборка секций и страниц"
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".DS_Store", "__pycache__"}


def git(*args, cwd=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True,
                          text=True, timeout=60).stdout.strip()


def fetch():
    if not os.path.isdir(os.path.join(CACHE, ".git")):
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        git("clone", "--quiet", "--branch", BRANCH, REPO, CACHE)
    else:
        git("fetch", "--quiet", "origin", BRANCH, cwd=CACHE)
        git("reset", "--quiet", "--hard", f"origin/{BRANCH}", cwd=CACHE)
    return git("log", "-1", "--format=%h %cs %s", cwd=CACHE)


def merge_skill_md(src, dst):
    new = open(src, encoding="utf-8").read()
    if os.path.exists(dst):
        old = open(dst, encoding="utf-8").read()
        if BODY_MARK in old and BODY_MARK in new:
            new = old[:old.index(BODY_MARK)] + new[new.index(BODY_MARK):]
    changed = not os.path.exists(dst) or open(dst, encoding="utf-8").read() != new
    if changed:
        open(dst, "w", encoding="utf-8").write(new)
    return changed


def sync_tree(src, dst):
    changed = []
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP]
        rel = os.path.relpath(root, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in files:
            if f in SKIP or f.endswith(".pyc"):
                continue
            s, d = os.path.join(root, f), os.path.join(dst, rel, f)
            r = os.path.normpath(os.path.join(rel, f))
            if r == "SKILL.md":
                if merge_skill_md(s, d):
                    changed.append(r)
                continue
            if not os.path.exists(d) or open(s, "rb").read() != open(d, "rb").read():
                shutil.copy2(s, d)
                changed.append(r)
    return changed


def main():
    try:
        head = fetch()
    except Exception as e:  # сеть, доступ, git не установлен
        print(f"ВНИМАНИЕ: не удалось проверить репозиторий ({e}); работаю на текущей версии скилла")
        return 0
    src = os.path.join(CACHE, "creatium-pages")
    if not os.path.isdir(src):
        print("ВНИМАНИЕ: в репозитории нет папки creatium-pages/; ничего не меняю")
        return 0
    changed = sync_tree(src, SKILL_DIR)
    if changed:
        print(f"Обновлено из репозитория ({head}): " + ", ".join(sorted(changed)))
        print("Перечитай SKILL.md: правила могли измениться.")
    else:
        print(f"Скилл актуален ({head})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
