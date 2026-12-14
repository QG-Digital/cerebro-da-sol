"""Gancho do Claude Code: acende os instrumentos do Cerebro da Sol a cada ferramenta usada.
O Claude Code manda um JSON pela entrada padrao antes de cada ferramenta (PreToolUse).
Este script so grava um sinal em sinais/ e sai rapido; nunca bloqueia o Claude."""
import sys, os, json, time, re

BASE = os.path.dirname(os.path.abspath(__file__))
SINAIS = os.path.join(BASE, "sinais")
NOTAS = os.path.join(BASE, "notas")
TRAVA = os.path.join(SINAIS, ".ultimo")


def curto(t, n=60):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[:n - 1] + "…"


def dominio(url):
    m = re.match(r"https?://([^/]+)", str(url))
    return m.group(1) if m else curto(url, 40)


def classificar(nome, ent):
    n = nome.lower()
    if n in ("webfetch",) or "browser" in n or "chrome" in n or "navigate" in n:
        return "navegador", dominio(ent.get("url", "")) if ent.get("url") else ""
    if n in ("websearch",) or "search" in n and "web" in n:
        return "pesquisa", curto(ent.get("query", ""))
    if n == "skill":
        return "skill", curto(ent.get("skill", ""))
    if n in ("bash", "powershell") or "bash" in n:
        return "codigo", curto(ent.get("command", ""), 50)
    if n in ("read", "write", "edit", "multiedit", "glob", "grep", "notebookedit"):
        alvo = ent.get("file_path") or ent.get("path") or ent.get("pattern") or ""
        return "arquivo", os.path.basename(str(alvo).rstrip("\\/")) or curto(alvo, 40)
    if n.startswith("mcp__"):
        partes = nome.split("__")
        serv = partes[1] if len(partes) > 1 else nome
        s = serv.lower()
        if "remote-devices" in s and "device" in nome.lower():
            return "arquivo", os.path.basename(str(ent.get("path") or (ent.get("paths") or [""])[0]).rstrip("\\/"))
        if "bedhosting" in s or "minecraft" in s:
            return "minecraft", partes[-1].replace("_", " ")
        if "memory" in s:
            return "memoria", partes[-1].replace("_", " ")
        if "canva" in s or "image" in s:
            return "imagem", partes[-1].replace("_", " ")
        return "conector", serv.replace("_", " ")
    if n in ("task", "agent"):
        return "skill", "ajudante: " + curto(ent.get("description", ""), 40)
    return None, None


def main():
    try:
        d = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return
    nome = d.get("tool_name") or ""
    ent = d.get("tool_input") or {}
    if not isinstance(ent, dict):
        ent = {}
    acao, det = classificar(nome, ent)
    if not acao:
        return
    sinal = {"acao": acao, "detalhe": det or ""}
    # leu uma nota do Cerebro? a estrela vai ate ela
    caminho = str(ent.get("file_path") or "")
    if caminho and os.path.normcase(os.path.abspath(caminho)).startswith(os.path.normcase(NOTAS)) and caminho.endswith(".md"):
        sinal["ler"] = [os.path.splitext(os.path.basename(caminho))[0]]
    # nao repete o mesmo sinal em menos de 1,5 s
    chave = acao + "|" + sinal["detalhe"]
    try:
        with open(TRAVA, encoding="utf-8") as f:
            ult, t = f.read().split("\n", 1)[0], os.path.getmtime(TRAVA)
        if ult == chave and time.time() - t < 1.5:
            return
    except Exception:
        pass
    os.makedirs(SINAIS, exist_ok=True)
    nomearq = time.strftime("%Y%m%d_%H%M%S") + "_%06d_cc.json" % (int(time.time() * 1e6) % 1000000)
    tmp = os.path.join(SINAIS, nomearq + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sinal, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(SINAIS, nomearq))
    with open(TRAVA, "w", encoding="utf-8") as f:
        f.write(chave)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
