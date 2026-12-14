"""Cerebro da Sol - servidor local, janela, mini painel e icone perto do relogio.

Uso: python app.py [--bandeja] [--navegador] [--ativar-inicio] [--desativar-inicio]
  --bandeja           abre escondido (so o icone e o mini painel), usado ao ligar o PC
  --navegador         abre no navegador em vez da janela propria
  --ativar-inicio     liga o "iniciar com o Windows" e sai
"""
import os, sys, json, time, threading, subprocess, webbrowser, mimetypes
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, unquote
import cerebro
import pc

BASE = cerebro.BASE
STATIC = os.path.join(BASE, "static")
INDEX = os.path.join(STATIC, "index.html")
CONFIG = os.path.join(BASE, "config.json")
PORTA = 8790
NOME_INICIO = "CerebroDaSol"
EH_WINDOWS = sys.platform.startswith("win")


# ---------------- configuracao ----------------
def ler_config():
    c = {"mini_painel": True, "mini_x": None, "mini_y": None}
    try:
        with open(CONFIG, encoding="utf-8") as f:
            c.update(json.load(f))
    except Exception:
        pass
    return c


def gravar_config(c):
    try:
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


CFG = ler_config()


# ---------------- iniciar com o Windows ----------------
def comando_inicio():
    if getattr(sys, "frozen", False):
        return '"%s" --bandeja' % sys.executable
    py = sys.executable
    pyw = os.path.join(os.path.dirname(py), "pythonw.exe")
    if os.path.exists(pyw):
        py = pyw
    return '"%s" "%s" --bandeja' % (py, os.path.abspath(__file__))


def inicio_ligado():
    if not EH_WINDOWS:
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
            winreg.QueryValueEx(k, NOME_INICIO)
            return True
    except Exception:
        return False


def definir_inicio(ligar):
    if not EH_WINDOWS:
        return False
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0,
                        winreg.KEY_SET_VALUE) as k:
        if ligar:
            winreg.SetValueEx(k, NOME_INICIO, 0, winreg.REG_SZ, comando_inicio())
        else:
            try:
                winreg.DeleteValue(k, NOME_INICIO)
            except FileNotFoundError:
                pass
    return ligar


# ---------------- eventos (luz) ----------------
class Hub:
    def __init__(self):
        self.cond = threading.Condition()
        self.evs, self.ultimo, self.ouvintes = [], 0, []

    def publicar(self, ev):
        with self.cond:
            self.ultimo += 1
            ev = dict(ev, id=self.ultimo, ts=time.time())
            self.evs.append(ev)
            self.evs = self.evs[-200:]
            self.cond.notify_all()
        for f in list(self.ouvintes):
            try:
                f(ev)
            except Exception:
                pass
        return ev

    def esperar(self, depois, t=15):
        with self.cond:
            self.cond.wait_for(lambda: self.ultimo > depois, timeout=t)
            return [e for e in self.evs if e["id"] > depois]


HUB = Hub()


def normalizar_sinal(d):
    """Aceita {"ler":[...]} / {"buscar":"..."} / {"escrever":[...]} vindos da Sol."""
    ev = {"tipo": "luz", "motivo": str(d.get("motivo", ""))[:200]}
    ler = d.get("ler") or d.get("notas") or []
    if isinstance(ler, str):
        ler = [ler]
    ev["ler"] = [cerebro.resolver(str(x)) or str(x) for x in ler][:20]
    esc = d.get("escrever") or []
    if isinstance(esc, str):
        esc = [esc]
    ev["escrever"] = [cerebro.resolver(str(x)) or str(x) for x in esc][:20]
    acao = str(d.get("acao", "")).strip().lower()
    if acao:
        ev["acao"] = acao[:30]
        ev["detalhe"] = str(d.get("detalhe", ""))[:140]
    if d.get("buscar"):
        ev["buscar"] = str(d["buscar"])[:120]
        ach = d.get("achados")
        ev["achados"] = ach if isinstance(ach, list) else [x["id"] for x in cerebro.buscar(ev["buscar"])[:8]]
    return ev


def vigia():
    """Le a pasta sinais/ e percebe notas novas ou alteradas."""
    assinatura = None
    while True:
        try:
            for nome in sorted(os.listdir(cerebro.SINAIS)):
                if not nome.lower().endswith(".json"):
                    continue
                p = os.path.join(cerebro.SINAIS, nome)
                try:
                    with open(p, encoding="utf-8-sig") as f:
                        d = json.load(f)
                except Exception:
                    if time.time() - os.path.getmtime(p) < 3:
                        continue  # ainda sendo gravado
                    d = None
                try:
                    os.remove(p)
                except OSError:
                    pass
                if isinstance(d, dict):
                    HUB.publicar(normalizar_sinal(d))
            atual = {}
            for nome in os.listdir(cerebro.NOTAS):
                if nome.lower().endswith(".md"):
                    try:
                        atual[nome[:-3]] = os.path.getmtime(os.path.join(cerebro.NOTAS, nome))
                    except OSError:
                        pass
            if assinatura is not None and atual != assinatura:
                novas = [k for k in atual if k not in assinatura]
                alteradas = [k for k in atual if k in assinatura and atual[k] != assinatura[k]]
                apagadas = [k for k in assinatura if k not in atual]
                HUB.publicar({"tipo": "mudou", "novas": novas, "alteradas": alteradas, "apagadas": apagadas})
            assinatura = atual
        except Exception:
            pass
        time.sleep(0.4)


# ---------------- janelas ----------------
JAN = {"main": None, "mini": None, "icone": None}


def mostrar_principal():
    w = JAN["main"]
    if w is None:
        webbrowser.open("http://127.0.0.1:%d/" % PORTA)
        return
    try:
        w.show()
        w.restore()
        w.on_top = True
        w.on_top = False
    except Exception:
        pass


def mini_visivel(ligar):
    CFG["mini_painel"] = bool(ligar)
    gravar_config(CFG)
    w = JAN["mini"]
    if w is not None:
        try:
            w.show() if ligar else w.hide()
        except Exception:
            pass
    if JAN["icone"] is not None:
        try:
            JAN["icone"].update_menu()
        except Exception:
            pass


def sair():
    try:
        if JAN["icone"] is not None:
            JAN["icone"].stop()
    except Exception:
        pass
    os._exit(0)


# ---------------- servidor ----------------
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _bytes(self, b, tipo, code=200):
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def _json(self, obj, code=200):
        self._bytes(json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", code)

    def _sse(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        ultimo = HUB.ultimo
        try:
            self.wfile.write(b"retry: 1500\n\n")
            self.wfile.flush()
            while True:
                evs = HUB.esperar(ultimo, 15)
                if not evs:
                    self.wfile.write(b": oi\n\n")
                for e in evs:
                    ultimo = e["id"]
                    self.wfile.write(("data: %s\n\n" % json.dumps(e, ensure_ascii=False)).encode("utf-8"))
                self.wfile.flush()
        except Exception:
            pass
        self.close_connection = True

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path in ("/", "/index.html", "/mini"):
            with open(INDEX, "rb") as f:
                self._bytes(f.read(), "text/html; charset=utf-8")
        elif u.path.startswith("/static/"):
            p = os.path.normpath(os.path.join(STATIC, unquote(u.path[8:])))
            if not p.startswith(STATIC) or not os.path.isfile(p):
                return self._json({"erro": "Não encontrado"}, 404)
            with open(p, "rb") as f:
                self._bytes(f.read(), mimetypes.guess_type(p)[0] or "application/octet-stream")
        elif u.path == "/api/ping":
            self._json({"app": "cerebro-sol"})
        elif u.path == "/api/eventos":
            self._sse()
        elif u.path == "/api/graph":
            self._json(cerebro.grafo())
        elif u.path == "/api/nota":
            n = cerebro.ler(q.get("id", [""])[0])
            self._json(n or {"erro": "Nota não encontrada"}, 200 if n else 404)
        elif u.path == "/api/busca":
            self._json(cerebro.buscar(q.get("q", [""])[0]))
        elif u.path == "/api/pc":
            self._json(pc.estado())
        elif u.path == "/api/historico":
            self._json([e for e in HUB.evs if e.get("tipo") == "luz"][-12:])
        elif u.path == "/api/config":
            self._json({"mini_painel": CFG.get("mini_painel", True), "iniciar_com_windows": inicio_ligado(),
                        "janela": JAN["main"] is not None, "windows": EH_WINDOWS,
                        "rede_pais": CFG.get("rede_pais", True)})
        else:
            self._json({"erro": "Não encontrado"}, 404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        try:
            d = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return self._json({"erro": "JSON inválido"}, 400)
        if self.path == "/api/nota":
            nid = cerebro.salvar(d.get("id"), d.get("titulo"), d.get("tipo"), d.get("tags"), d.get("corpo"),
                                 d.get("apelidos"))
            self._json({"id": nid})
        elif self.path == "/api/apagar":
            self._json({"ok": cerebro.apagar(d.get("id", ""))})
        elif self.path == "/api/luz":
            self._json(HUB.publicar(normalizar_sinal(d)))
        elif self.path == "/api/janela":
            acao = d.get("acao")
            if acao == "abrir":
                mostrar_principal()
            elif acao == "mini":
                mini_visivel(d.get("ligar", True))
            elif acao == "sair":
                threading.Timer(0.2, sair).start()
            self._json({"ok": True})
        elif self.path == "/api/config":
            if "iniciar_com_windows" in d:
                try:
                    definir_inicio(bool(d["iniciar_com_windows"]))
                except Exception as e:
                    return self._json({"erro": "Não consegui mudar o início com o Windows: %s" % e}, 500)
            if "mini_painel" in d:
                mini_visivel(d["mini_painel"])
            if "rede_pais" in d:
                CFG["rede_pais"] = bool(d["rede_pais"])
                gravar_config(CFG)
            self._json({"ok": True, "iniciar_com_windows": inicio_ligado()})
        else:
            self._json({"erro": "Não encontrado"}, 404)


class Servidor(ThreadingHTTPServer):
    daemon_threads = True


def ja_aberto():
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/ping" % PORTA, timeout=1) as r:
            return json.load(r).get("app") == "cerebro-sol"
    except Exception:
        return False


def pedir(acao):
    try:
        r = urllib.request.Request("http://127.0.0.1:%d/api/janela" % PORTA, json.dumps({"acao": acao}).encode(),
                                   {"Content-Type": "application/json"})
        urllib.request.urlopen(r, timeout=2).read()
    except Exception:
        pass


# ---------------- icone perto do relogio ----------------
def garantir(mod, pacote):
    try:
        return __import__(mod)
    except ImportError:
        if getattr(sys, "frozen", False):
            return None
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", pacote], capture_output=True)
        try:
            return __import__(mod)
        except ImportError:
            return None


def criar_icone():
    if not EH_WINDOWS or garantir("pystray", "pystray") is None or garantir("PIL", "pillow") is None:
        return None
    import pystray
    from PIL import Image
    pasta = os.path.join(STATIC, "icone")
    try:
        parado = Image.open(os.path.join(pasta, "bandeja.png"))
        quadros = [Image.open(os.path.join(pasta, "brilho_%02d.png" % i)) for i in range(12)]
    except Exception:
        return None

    menu = pystray.Menu(
        pystray.MenuItem("Abrir o Cérebro", lambda i, it: mostrar_principal(), default=True),
        pystray.MenuItem("Mini painel", lambda i, it: mini_visivel(not CFG.get("mini_painel", True)),
                         checked=lambda it: CFG.get("mini_painel", True)),
        pystray.MenuItem("Iniciar com o Windows", lambda i, it: definir_inicio(not inicio_ligado()),
                         checked=lambda it: inicio_ligado()),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Sair", lambda i, it: sair()),
    )
    icone = pystray.Icon("cerebro-sol", parado, "Cérebro da Sol", menu)
    estado = {"ate": 0, "rodando": False}

    def brilhar(ev):
        if ev.get("tipo") not in ("luz", "mudou"):
            return
        estado["ate"] = time.time() + 4
        if estado["rodando"]:
            return
        estado["rodando"] = True

        def animar():
            k = 0
            while time.time() < estado["ate"]:
                icone.icon = quadros[k % len(quadros)]
                k += 1
                time.sleep(0.09)
            icone.icon = parado
            estado["rodando"] = False
        threading.Thread(target=animar, daemon=True).start()

    HUB.ouvintes.append(brilhar)
    return icone


def area_util():
    """Canto de baixo, perto do relogio (respeita a barra de tarefas)."""
    try:
        import ctypes
        from ctypes import wintypes
        r = wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0)
        return r.right, r.bottom
    except Exception:
        return 1920, 1040


# ---------------- principal ----------------
def main():
    args = sys.argv[1:]
    if "--ativar-inicio" in args:
        definir_inicio(True); return
    if "--desativar-inicio" in args:
        definir_inicio(False); return
    bandeja = "--bandeja" in args

    if ja_aberto():
        if not bandeja:
            pedir("abrir")
        return

    srv = Servidor(("127.0.0.1", PORTA), H)
    threading.Thread(target=vigia, daemon=True).start()
    try:
        pc.iniciar(HUB, CFG, garantir)
    except Exception:
        pass
    url = "http://127.0.0.1:%d/" % PORTA

    webview = None
    if "--navegador" not in args:
        webview = garantir("webview", "pywebview")
    if webview is None:
        print("Cérebro da Sol em", url, "(feche esta janela para parar)")
        webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
        return

    threading.Thread(target=srv.serve_forever, daemon=True).start()
    icone = criar_icone()
    JAN["icone"] = icone

    principal = webview.create_window("Cérebro da Sol", url, width=1400, height=880, min_size=(900, 600),
                                      background_color="#0D1029", hidden=bandeja)
    JAN["main"] = principal

    def fechando():
        if JAN["icone"] is None:
            return True  # sem icone na bandeja: fecha de verdade
        try:
            principal.hide()
        except Exception:
            pass
        return False
    principal.events.closing += fechando

    mw, mh = 340, 214
    dx, dy = area_util()
    x = CFG.get("mini_x") if CFG.get("mini_x") is not None else dx - mw - 14
    y = CFG.get("mini_y") if CFG.get("mini_y") is not None else dy - mh - 14
    mini = webview.create_window("Sol", url + "mini", width=mw, height=mh, x=x, y=y, frameless=True,
                                 on_top=True, easy_drag=True, resizable=False, background_color="#0D1029",
                                 hidden=not CFG.get("mini_painel", True))
    JAN["mini"] = mini

    def moveu(px, py):
        CFG["mini_x"], CFG["mini_y"] = px, py
        gravar_config(CFG)
    try:
        mini.events.moved += moveu
    except Exception:
        pass

    if icone is not None:
        icone.run_detached()
    webview.start(private_mode=False)
    sair()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        with open(os.path.join(BASE, "cerebro_log.txt"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%d/%m/%Y %H:%M:%S ") + traceback.format_exc() + "\n")
        raise
