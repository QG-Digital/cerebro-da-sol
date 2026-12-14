"""Linha de comando do Cerebro (para a Sol escrever em codigo). Cada leitura acende a luz no mapa.
  python sol.py lista | ver ID | busca TEXTO | add "Titulo" --tipo projeto --tags a,b --texto "..."
  python sol.py anexar ID "texto datado" | apagar ID | luz ID [ID...] [--motivo "..."]"""
import sys, json, argparse
import cerebro as c


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return
    cmd = a[0]
    if cmd == "lista":
        for n in c.grafo()["nodes"]:
            print("%-12s %-32s grau=%d" % (n["tipo"], n["id"], n["grau"]))
    elif cmd == "ver":
        nid = c.resolver(a[1]) or a[1]
        n = c.ler(nid)
        if n:
            c.sinal(ler=[nid])
        print(json.dumps(n, ensure_ascii=False, indent=1) if n else "nao achei")
    elif cmd == "busca":
        q = " ".join(a[1:]); r = c.buscar(q)
        c.sinal(buscar=q, achados=[x["id"] for x in r[:8]])
        for x in r: print(x["id"], "-", x["titulo"])
    elif cmd == "luz":
        p = argparse.ArgumentParser(); p.add_argument("ids", nargs="+"); p.add_argument("--motivo", default="")
        x = p.parse_args(a[1:]); c.sinal(ler=[c.resolver(i) or i for i in x.ids], motivo=x.motivo); print("ok")
    elif cmd == "add":
        p = argparse.ArgumentParser(); p.add_argument("titulo"); p.add_argument("--tipo", default="guia")
        p.add_argument("--tags", default=""); p.add_argument("--texto", default="")
        x = p.parse_args(a[1:]); nid = c.salvar(None, x.titulo, x.tipo, x.tags, x.texto)
        c.sinal(escrever=[nid]); print(nid)
    elif cmd == "anexar":
        nid = c.resolver(a[1]) or a[1]
        ok = c.anexar(nid, " ".join(a[2:]))
        if ok: c.sinal(escrever=[nid])
        print("ok" if ok else "nao achei")
    elif cmd == "apagar":
        print("apagada" if c.apagar(a[1]) else "nao achei")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
