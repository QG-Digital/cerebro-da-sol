"""Central do PC: apps abertos, uso da máquina, radar de rede e as falas da Sol no Minecraft.

Só lê. Não fecha programa, não bloqueia conexão, não mexe em arquivo.
O app.py chama iniciar(HUB, CFG) e serve estado() em /api/pc.
"""
import os, json, time, threading, ipaddress, urllib.request

ps = None  # psutil (instalado na primeira vez pelo app.py)

# ---------------- catálogo de apps conhecidos ----------------
# (trecho do nome do .exe, trecho obrigatório no caminho ou na linha de comando, id, nome, categoria, nota, estado quando aberto)
CATALOGO = [
    ("league of legends.exe", "", "lol-partida", "LoL (em partida)", "jogo", "jogos-e-emuladores|jogos", "Jogando LoL"),
    ("leagueclientux.exe", "", "lol", "League of Legends", "jogo", "jogos-e-emuladores|jogos", "No cliente do LoL"),
    ("javaw.exe", "minecraft", "minecraft", "Minecraft", "jogo", "minecraft-modpack|jogos", "Jogando Minecraft"),
    ("java.exe", "minecraft", "minecraft", "Minecraft", "jogo", "minecraft-modpack|jogos", "Jogando Minecraft"),
    ("gdlauncher", "", "gdlauncher", "GDLauncher", "jogo", "minecraft-modpack|jogos", ""),
    ("hytale", "", "hytale", "Hytale", "jogo", "jogos-e-emuladores|jogos", "Jogando Hytale"),
    ("warcraft iii", "", "wc3", "Warcraft III", "jogo", "mapas-de-warcraft-iii|jogos", "Jogando Warcraft III"),
    ("war3.exe", "", "wc3", "Warcraft III", "jogo", "mapas-de-warcraft-iii|jogos", "Jogando Warcraft III"),
    ("battle.net.exe", "", "battlenet", "Battle.net", "jogo", "jogos-e-emuladores|jogos", ""),
    ("steam.exe", "", "steam", "Steam", "jogo", "jogos-e-emuladores|jogos", ""),
    ("epicgameslauncher", "", "epic", "Epic Games", "jogo", "jogos-e-emuladores|jogos", ""),
    ("artix", "", "artix", "Artix", "jogo", "jogos-e-emuladores|jogos", ""),
    ("flashpoint", "", "flashpoint", "Flashpoint", "jogo", "jogos-e-emuladores|jogos", "Jogando no Flashpoint"),
    ("horizon-launcher", "", "horizon", "Horizon Launcher", "jogo", "jogos-e-emuladores|jogos", ""),
    ("ltk manager", "", "ltk", "LTK Manager", "jogo", "skins-de-lol-no-ltk|jogos", ""),
    ("obs64.exe", "", "obs", "OBS (gravando?)", "midia", "editor-de-video-da-sol|midias", "Com o OBS aberto"),
    ("capcut.exe", "", "capcut", "CapCut", "midia", "editor-de-video-da-sol|midias", ""),
    ("vlc.exe", "", "vlc", "VLC", "midia", "imagens-e-midias|midias", ""),
    ("reaper.exe", "", "reaper", "Reaper", "midia", "vocalstudio|midias", ""),
    ("openutau.exe", "", "openutau", "OpenUtau", "midia", "vocalstudio|midias", ""),
    ("canva.exe", "", "canva", "Canva", "design", "imagens-e-midias|midias", ""),
    ("firefox.exe", "", "firefox", "Firefox", "web", "pc-do-felipe|meu-pc", ""),
    ("discord.exe", "", "discord", "Discord", "conversa", "felipe-d1|eu", ""),
    ("telegram.exe", "", "telegram", "Telegram", "conversa", "felipe-d1|eu", ""),
    ("whatsapp", "", "whatsapp", "WhatsApp", "conversa", "felipe-d1|eu", ""),
    ("betterbird.exe", "", "betterbird", "Betterbird", "conversa", "felipe-d1|eu", ""),
    ("claude.exe", "", "claude", "Claude", "sol", "sol-personagem|cerebro-da-sol", ""),
    ("code.exe", "", "vscode", "VS Code", "dev", "pc-do-felipe|meu-pc", ""),
    ("notepad++.exe", "", "npp", "Notepad++", "dev", "pc-do-felipe|meu-pc", ""),
    ("filezilla.exe", "", "filezilla", "FileZilla", "dev", "pc-do-felipe|meu-pc", ""),
    ("ollama", "", "ollama", "Ollama (IA local)", "sol", "ia-local|meu-pc", ""),
    ("pythonw.exe", "solcerebro", "sol-mc", "Sol no Minecraft", "sol", "sol-no-minecraft|jogos", ""),
    ("python.exe", "solcerebro", "sol-mc", "Sol no Minecraft", "sol", "sol-no-minecraft|jogos", ""),
    ("pythonw.exe", "painelsol", "painel-sol", "Painel Sol", "sol", "painel-sol|cerebro-da-sol", ""),
    ("server.exe", "localinsta", "localinsta", "LocalInsta", "trabalho", "localinsta|trabalho", ""),
    ("phoenixusbpro", "", "phoenix", "PhoenixUSB Pro", "trabalho", "phoenixusb-pro|meu-pc", ""),
    ("anydesk.exe", "", "anydesk", "AnyDesk (acesso remoto)", "alerta", "pc-do-felipe|meu-pc", ""),
    ("sumatrapdf", "", "sumatra", "SumatraPDF", "trabalho", "documentos-e-planilhas|trabalho", ""),
    ("excel.exe", "", "excel", "Excel", "trabalho", "documentos-e-planilhas|trabalho", ""),
    ("pbidesktop", "", "powerbi", "Power BI", "trabalho", "documentos-e-planilhas|trabalho", ""),
]

# processos do Windows e de navegador que conversam com a internet o tempo todo (não são alerta)
CONHECIDOS = {
    "svchost.exe", "system", "lsass.exe", "services.exe", "explorer.exe", "searchhost.exe", "searchapp.exe",
    "msedge.exe", "msedgewebview2.exe", "firefox.exe", "chrome.exe", "onedrive.exe", "smartscreen.exe",
    "msmpeng.exe", "mpdefendercoreservice.exe", "nissrv.exe", "wudfhost.exe", "backgroundtaskhost.exe",
    "runtimebroker.exe", "startmenuexperiencehost.exe", "textinputhost.exe", "widgets.exe", "spoolsv.exe",
    "python.exe", "pythonw.exe", "node.exe", "git.exe", "git-remote-https.exe", "java.exe", "javaw.exe",
    "riotclientservices.exe", "riotclientux.exe", "leagueclient.exe", "leagueclientuxrender.exe",
    "steamwebhelper.exe", "agent.exe", "cefsharp.browsersubprocess.exe", "claude.exe", "crashpad_handler.exe",
}
PAISES_DE_OLHO = {"RU": "Rússia", "CN": "China", "KP": "Coreia do Norte", "IR": "Irã", "BY": "Belarus"}

S = {"ok": False, "erro": "", "apps": [], "cpu": 0, "ram": 0, "up": 0, "down": 0, "procs": [], "alertas": 0,
     "atualizado": 0, "rede_em": 0}
_paises = {}       # ip -> {"cc":..,"pais":..}
_desde = {}        # id do app -> quando apareceu
_lock = threading.Lock()


def _lower(x):
    return (x or "").lower()


def _apps():
    vistos = {}
    for p in ps.process_iter(["name", "exe", "create_time"]):
        try:
            nome = _lower(p.info["name"])
            if not nome:
                continue
            for trecho, exige, aid, titulo, cat, nota, estado in CATALOGO:
                if trecho not in nome or aid in vistos:
                    continue
                if exige:
                    alvo = _lower(p.info.get("exe"))
                    if exige not in alvo:
                        try:
                            alvo += " " + _lower(" ".join(p.cmdline()))
                        except Exception:
                            pass
                    if exige not in alvo:
                        continue
                vistos[aid] = {"id": aid, "nome": titulo, "cat": cat, "nota": nota, "estado": estado,
                               "desde": _desde.setdefault(aid, p.info.get("create_time") or time.time())}
                break
        except Exception:
            continue
    for k in list(_desde):
        if k not in vistos:
            _desde.pop(k, None)
    # se o LoL está em partida, o cliente some da lista (fica só a partida)
    if "lol-partida" in vistos:
        vistos.pop("lol", None)
    return sorted(vistos.values(), key=lambda a: a["desde"])


def _publico(ip):
    try:
        a = ipaddress.ip_address(ip)
        return a.is_global
    except Exception:
        return False


def _buscar_paises(ips, cfg):
    if not cfg.get("rede_pais", True):
        return
    novos = [ip for ip in ips if ip not in _paises][:90]
    if not novos:
        return
    try:
        corpo = json.dumps([{"query": ip} for ip in novos]).encode()
        r = urllib.request.Request("http://ip-api.com/batch?fields=status,country,countryCode,query", corpo,
                                   {"Content-Type": "application/json"})
        with urllib.request.urlopen(r, timeout=6) as resp:
            for d in json.load(resp):
                if d.get("status") == "success":
                    _paises[d["query"]] = {"cc": d.get("countryCode", ""), "pais": d.get("country", "")}
                else:
                    _paises[d.get("query", "")] = {"cc": "", "pais": ""}
    except Exception:
        for ip in novos:
            _paises.setdefault(ip, None)  # tenta de novo na próxima


def _rede(cfg):
    por_pid = {}
    for c in ps.net_connections(kind="inet"):
        try:
            if c.status != "ESTABLISHED" or not c.raddr or not _publico(c.raddr.ip):
                continue
            por_pid.setdefault(c.pid or 0, set()).add(c.raddr.ip)
        except Exception:
            continue
    todos = set()
    for ips in por_pid.values():
        todos |= ips
    _buscar_paises([ip for ip in todos if _paises.get(ip) is None], cfg)
    procs = []
    for pid, ips in por_pid.items():
        nome, exe = "?", ""
        try:
            p = ps.Process(pid)
            nome, exe = p.name(), p.exe() or ""
        except Exception:
            nome = "Sistema" if pid in (0, 4) else "pid %s" % pid
        paises = {}
        for ip in ips:
            info = _paises.get(ip) or {}
            cc = info.get("cc") or "??"
            paises.setdefault(cc, {"cc": cc, "pais": info.get("pais", ""), "n": 0})["n"] += 1
        n = _lower(nome)
        conhecido = n in CONHECIDOS or any(t[0] in n for t in CATALOGO)
        motivos = []
        lexe = _lower(exe)
        if "\\appdata\\local\\temp\\" in lexe or "\\windows\\temp\\" in lexe:
            motivos.append("roda da pasta Temp")
        olho = [PAISES_DE_OLHO[c] for c in paises if c in PAISES_DE_OLHO]
        if olho and not conhecido:
            motivos.append("fala com " + ", ".join(olho) + " e não é um app conhecido")
        if not conhecido and len(ips) >= 25:
            motivos.append("%d endereços diferentes ao mesmo tempo" % len(ips))
        procs.append({"pid": pid, "nome": nome, "exe": exe, "conexoes": len(ips), "conhecido": conhecido,
                      "paises": sorted(paises.values(), key=lambda x: -x["n"]), "alerta": motivos})
    procs.sort(key=lambda p: (-len(p["alerta"]), -p["conexoes"]))
    return procs[:40]


def _laco(cfg):
    ultimo_io, ultimo_t, ultima_rede = None, time.time(), 0
    ps.cpu_percent(None)
    while True:
        try:
            apps = _apps()
            io = ps.net_io_counters()
            agora = time.time()
            up = down = 0
            if ultimo_io:
                dt = max(.5, agora - ultimo_t)
                up = (io.bytes_sent - ultimo_io.bytes_sent) / dt
                down = (io.bytes_recv - ultimo_io.bytes_recv) / dt
            ultimo_io, ultimo_t = io, agora
            with _lock:
                S.update(ok=True, erro="", apps=apps, cpu=ps.cpu_percent(None), ram=ps.virtual_memory().percent,
                         up=up, down=down, atualizado=agora)
            if agora - ultima_rede > 6:
                ultima_rede = agora
                procs = _rede(cfg)
                with _lock:
                    S.update(procs=procs, alertas=sum(1 for p in procs if p["alerta"]), rede_em=agora)
        except Exception as e:
            with _lock:
                S["erro"] = str(e)[:200]
        time.sleep(2.5)


# ---------------- falas da Sol no Minecraft ----------------
def _achar_falas(cfg):
    if cfg.get("falas_sol"):
        return cfg["falas_sol"]
    for letra in "DEFGHIJKC":
        p = "%s:\\Claude\\SolCerebro\\dados\\falas_sol.jsonl" % letra
        if os.path.exists(p):
            return p
    return None


def _texto_fala(linha):
    try:
        d = json.loads(linha)
    except Exception:
        return linha.strip()
    if isinstance(d, dict):
        for k in ("texto", "fala", "msg", "mensagem", "text", "conteudo"):
            if d.get(k):
                return str(d[k])
        return ""
    return str(d)


def _laco_falas(hub, cfg):
    caminho, pos = None, None
    while True:
        try:
            if not caminho or not os.path.exists(caminho):
                caminho, pos = _achar_falas(cfg), None
            if caminho:
                tam = os.path.getsize(caminho)
                if pos is None or tam < pos:
                    pos = tam  # começa do fim: só falas novas
                elif tam > pos:
                    with open(caminho, encoding="utf-8", errors="replace") as f:
                        f.seek(pos)
                        novas = f.read()
                        pos = f.tell()
                    for linha in novas.splitlines()[-5:]:
                        t = _texto_fala(linha).strip()
                        if t:
                            hub.publicar({"tipo": "luz", "acao": "minecraft", "detalhe": "[Sol] " + t[:110],
                                          "ler": ["sol-no-minecraft"], "motivo": ""})
        except Exception:
            pass
        time.sleep(1.5)


def iniciar(hub, cfg, garantir):
    threading.Thread(target=_laco_falas, args=(hub, cfg), daemon=True).start()

    def comecar():
        global ps
        S["erro"] = "Preparando (instalando o psutil na primeira vez)..."
        ps = garantir("psutil", "psutil")
        if ps is None:
            S["erro"] = "Não consegui instalar o psutil. Rode: pip install psutil"
            return
        _laco(cfg)
    threading.Thread(target=comecar, daemon=True).start()


def estado():
    with _lock:
        return json.loads(json.dumps(S))
