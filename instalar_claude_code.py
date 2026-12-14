"""Liga o Cerebro da Sol no Claude Code deste PC: skill, instrucao fixa e gancho das luzes."""
import os, sys, json, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
CLAUDE = os.path.join(os.path.expanduser("~"), ".claude")
MARCA_INI, MARCA_FIM = "<!-- cerebro-da-sol:inicio -->", "<!-- cerebro-da-sol:fim -->"

os.makedirs(os.path.join(CLAUDE, "skills", "cerebro-da-sol"), exist_ok=True)

# 1) skill
shutil.copyfile(os.path.join(BASE, "claude_code", "SKILL.md"),
                os.path.join(CLAUDE, "skills", "cerebro-da-sol", "SKILL.md"))
print("Skill cerebro-da-sol instalada.")

# 2) instrucao fixa (CLAUDE.md do usuario), sem duplicar
md = os.path.join(CLAUDE, "CLAUDE.md")
bloco = open(os.path.join(BASE, "claude_code", "CLAUDE_bloco.md"), encoding="utf-8").read().replace("{PASTA}", BASE)
atual = open(md, encoding="utf-8").read() if os.path.exists(md) else ""
if MARCA_INI in atual and MARCA_FIM in atual:
    a, resto = atual.split(MARCA_INI, 1)
    atual = a + resto.split(MARCA_FIM, 1)[1]
novo = atual.rstrip() + ("\n\n" if atual.strip() else "") + MARCA_INI + "\n" + bloco.strip() + "\n" + MARCA_FIM + "\n"
with open(md, "w", encoding="utf-8", newline="\n") as f:
    f.write(novo)
print("Instrucao fixa gravada em", md)

# 3) gancho PreToolUse em settings.json, mantendo o que ja existe
cfg_p = os.path.join(CLAUDE, "settings.json")
try:
    cfg = json.load(open(cfg_p, encoding="utf-8"))
except Exception:
    cfg = {}
py = sys.executable
pyw = os.path.join(os.path.dirname(py), "pythonw.exe")
if os.path.exists(pyw):
    py = pyw
cmd = '"%s" "%s"' % (py, os.path.join(BASE, "gancho_claude_code.py"))
hooks = cfg.setdefault("hooks", {})
lista = hooks.setdefault("PreToolUse", [])
lista[:] = [g for g in lista if not any("gancho_claude_code.py" in str(h.get("command", "")) for h in g.get("hooks", []))]
lista.append({"matcher": "*", "hooks": [{"type": "command", "command": cmd, "timeout": 5}]})
with open(cfg_p, "w", encoding="utf-8") as f:
    json.dump(cfg, f, ensure_ascii=False, indent=2)
print("Gancho das luzes ligado em", cfg_p)
print("\nPronto. Feche e abra o Claude Code pra valer.")
