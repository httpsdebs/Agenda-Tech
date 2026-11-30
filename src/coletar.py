"""Junta eventos manuais e feeds .ics, tira repetidos e eventos passados, e escreve docs/data/eventos.json."""
from __future__ import annotations
import json, sys, urllib.request
from datetime import date
from pathlib import Path

from . import ical
from .modelo import normalizar, slug

RAIZ = Path(__file__).resolve().parent.parent
UA = "agenda-tech/1.0 (+projeto pessoal; leitura de feeds publicos)"


def baixar(url: str, tempo: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=tempo) as r:
        return r.read().decode("utf-8", errors="replace")


def de_feed(feed: dict, texto: str, avisos: list) -> list[dict]:
    """Aplica os padrões do feed (cidade, uf, temas...) em cada evento lido do .ics."""
    padrao = {k: v for k, v in feed.items() if k not in ("nome", "url")}
    saida = []
    for b in ical.ler(texto):
        bruto = {**padrao, **{k: b[k] for k in ("nome", "inicio", "fim", "url") if b.get(k)}}
        bruto.setdefault("url", feed["url"])
        bruto["comunidade"] = feed["nome"]
        try:
            saida.append(normalizar(bruto, fonte=f"feed:{feed['nome']}"))
        except ValueError as e:
            avisos.append(f"[{feed['nome']}] ignorado: {e}")
    return saida


def deduplicar(eventos: list[dict]) -> list[dict]:
    """Mesmo dia + mesmo nome (sem acento/maiúscula) = mesmo evento. Vence o cadastro manual."""
    vistos: dict[tuple, dict] = {}
    for e in sorted(eventos, key=lambda x: x["fonte"] != "manual"):
        vistos.setdefault((e["inicio"], slug(e["nome"])), e)
    return list(vistos.values())


def montar(manuais: list[dict], feeds: list[dict], hoje: date, baixador=baixar):
    avisos, todos = [], []
    for b in manuais:
        try:
            todos.append(normalizar(b))
        except ValueError as e:
            avisos.append(f"[manual] ignorado: {e}")
    for f in [x for x in feeds if "_exemplo" not in x]:
        try:
            todos += de_feed(f, baixador(f["url"]), avisos)
        except Exception as e:  # feed fora do ar não derruba a agenda
            avisos.append(f"[{f.get('nome', f.get('url'))}] não consegui ler o feed: {e}")
    todos = [e for e in todos if e["fim"] >= hoje.isoformat()]
    todos = sorted(deduplicar(todos), key=lambda e: (e["inicio"], e["nome"]))
    return {"exemplo": False, "gerado_em": hoje.isoformat(), "eventos": todos}, avisos


def main() -> int:
    manuais = json.loads((RAIZ / "fontes" / "manual.json").read_text("utf-8"))
    feeds = json.loads((RAIZ / "fontes" / "feeds.json").read_text("utf-8"))
    painel, avisos = montar(manuais, feeds, date.today())
    for a in avisos:
        print("AVISO", a, file=sys.stderr)
    if not painel["eventos"]:
        print("Nenhum evento válido; mantendo o arquivo anterior.", file=sys.stderr)
        return 1
    destino = RAIZ / "docs" / "data" / "eventos.json"
    destino.write_text(json.dumps(painel, ensure_ascii=False, indent=1), "utf-8")
    # cópia em .js para a página abrir também com duplo clique (file://), onde o navegador bloqueia fetch
    (destino.parent / "eventos.js").write_text("window.EVENTOS=" + json.dumps(painel, ensure_ascii=False) + ";\n", "utf-8")
    print(f"{len(painel['eventos'])} eventos escritos em {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
