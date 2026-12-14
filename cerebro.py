"""Motor do Cerebro da Sol: notas .md com [[links]], grafo, busca, backlinks. So biblioteca padrao."""
import os, re, sys, json, time, unicodedata, datetime

if getattr(sys, "frozen", False):
    BASE = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE = os.path.dirname(os.path.abspath(__file__))
SINAIS = os.path.join(BASE, "sinais")
os.makedirs(SINAIS, exist_ok=True)
NOTAS = os.path.join(BASE, "notas")
os.makedirs(NOTAS, exist_ok=True)
LINK = re.compile(r"\[\[([^\]|#\n]+)(?:\|[^\]\n]*)?\]\]")
FM = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.S)
TIPOS = ["sol", "pessoa", "projeto", "negocio", "ferramenta", "guia", "pc", "vida"]


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "nota"


def _ler(path):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    meta, corpo = {}, txt
    m = FM.match(txt)
    if m:
        corpo = txt[m.end():]
        for linha in m.group(1).splitlines():
            if ":" in linha:
                k, v = linha.split(":", 1)
                meta[k.strip().lower()] = v.strip()
    nid = os.path.splitext(os.path.basename(path))[0]
    tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    return {
        "id": nid,
        "titulo": meta.get("titulo") or nid,
        "tipo": meta.get("tipo", "guia") if meta.get("tipo", "guia") in TIPOS else "guia",
        "tags": tags,
        "apelidos": [a.strip() for a in meta.get("apelidos", "").split(",") if a.strip()],
        "corpo": corpo.strip("\n"),
        "mtime": os.path.getmtime(path),
    }


def todas():
    notas = {}
    for nome in sorted(os.listdir(NOTAS)):
        if nome.lower().endswith(".md"):
            n = _ler(os.path.join(NOTAS, nome))
            notas[n["id"]] = n
    return notas


def _resolver(notas):
    mapa = {}
    for n in notas.values():
        mapa[n["titulo"].lower()] = n["id"]
        mapa[n["id"].lower()] = n["id"]
        mapa[slug(n["titulo"])] = n["id"]
        for a in n.get("apelidos", []):
            mapa.setdefault(a.lower(), n["id"])
            mapa.setdefault(slug(a), n["id"])
    return mapa


def grafo():
    notas = todas()
    mapa = _resolver(notas)
    nos = {i: {"id": i, "titulo": n["titulo"], "tipo": n["tipo"], "tags": n["tags"], "grau": 0,
               "mtime": n["mtime"]} for i, n in notas.items()}
    arestas, vistas = [], set()
    for i, n in notas.items():
        for alvo in LINK.findall(n["corpo"]):
            alvo = alvo.strip()
            j = mapa.get(alvo.lower()) or mapa.get(slug(alvo))
            if j is None:
                j = "?" + slug(alvo)
                nos.setdefault(j, {"id": j, "titulo": alvo, "tipo": "fantasma", "grau": 0})
            if j == i or (i, j) in vistas:
                continue
            vistas.add((i, j))
            arestas.append({"source": i, "target": j})
            nos[i]["grau"] += 1
            nos[j]["grau"] += 1
    return {"nodes": list(nos.values()), "edges": arestas, "tipos": TIPOS}


def ler(nid):
    notas = todas()
    n = notas.get(nid)
    if not n:
        return None
    mapa = _resolver(notas)
    saidas, entradas, vis = [], [], set()
    for alvo in LINK.findall(n["corpo"]):
        j = mapa.get(alvo.strip().lower()) or mapa.get(slug(alvo))
        chave = j or alvo.strip().lower()
        if chave in vis:
            continue
        vis.add(chave)
        saidas.append({"id": j, "titulo": notas[j]["titulo"] if j else alvo.strip(), "existe": bool(j)})
    for j, m in notas.items():
        if j == nid:
            continue
        for alvo in LINK.findall(m["corpo"]):
            if (mapa.get(alvo.strip().lower()) or mapa.get(slug(alvo))) == nid:
                entradas.append({"id": j, "titulo": m["titulo"]})
                break
    r = dict(n)
    r["saidas"], r["entradas"] = saidas, entradas
    return r


def salvar(nid, titulo, tipo, tags, corpo, apelidos=None):
    titulo = (titulo or "").strip() or "Sem titulo"
    if not nid:
        base = slug(titulo)
        nid, k = base, 2
        while os.path.exists(os.path.join(NOTAS, nid + ".md")):
            nid = "%s-%d" % (base, k)
            k += 1
    if isinstance(tags, list):
        tags = ", ".join(tags)
    tipo = tipo if tipo in TIPOS else "guia"
    if isinstance(apelidos, list):
        apelidos = ", ".join(apelidos)
    extra = "apelidos: %s\n" % apelidos if apelidos else ""
    txt = "---\ntitulo: %s\ntipo: %s\ntags: %s\n%s---\n%s\n" % (titulo, tipo, tags or "", extra, (corpo or "").strip("\n"))
    with open(os.path.join(NOTAS, nid + ".md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    return nid


def apagar(nid):
    p = os.path.join(NOTAS, os.path.basename(nid) + ".md")
    if os.path.isfile(p):
        os.remove(p)
        return True
    return False


def buscar(q):
    q = q.strip().lower()
    if not q:
        return []
    achados = []
    for i, n in todas().items():
        pts = 0
        if q in n["titulo"].lower():
            pts += 10
        if any(q in t.lower() for t in n["tags"]):
            pts += 5
        c = n["corpo"].lower().count(q)
        pts += min(c, 5)
        if pts:
            achados.append((pts, {"id": i, "titulo": n["titulo"], "tipo": n["tipo"]}))
    achados.sort(key=lambda x: -x[0])
    return [a[1] for a in achados]


def anexar(nid, texto):
    """Acrescenta uma linha datada ao fim de uma nota (uso da Sol)."""
    n = ler(nid)
    if not n:
        return False
    hoje = datetime.date.today().isoformat()
    corpo = n["corpo"].rstrip() + "\n- %s: %s" % (hoje, texto)
    salvar(nid, n["titulo"], n["tipo"], n["tags"], corpo, n.get("apelidos"))
    return True


def resolver(nome):
    """Acha o id de uma nota pelo id, título ou apelido."""
    notas = todas()
    if nome in notas:
        return nome
    m = _resolver(notas)
    return m.get(nome.strip().lower()) or m.get(slug(nome))


def sinal(**dados):
    """Grava um sinal de luz em sinais/ (o app anima e apaga). Ex.: sinal(ler=["localinsta"], motivo="...")."""
    dados.setdefault("quando", time.time())
    nome = "%s_%04d.json" % (datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f"), os.getpid() % 10000)
    tmp = os.path.join(SINAIS, nome + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(SINAIS, nome))
