"""Importa para fontes/manual.json os eventos que o Gemini (ou qualquer pesquisa) devolveu em JSON.

Uso:  python -m src.importar resposta_gemini.json
Tudo que entra fica com "verificado": false, e a página mostra o selo "Não verificado" até você
conferir o link oficial e trocar para true no manual.json.
"""
from __future__ import annotations
import json, re, sys
from datetime import date
from pathlib import Path

from .modelo import normalizar, slug

RAIZ = Path(__file__).resolve().parent.parent
MANUAL = RAIZ / "fontes" / "manual.json"


def extrair_json(texto: str):
    """Aceita resposta com ```json ... ```, texto antes/depois, lista ou {"eventos": [...]}."""
    m = re.search(r"```(?:json)?\s*(.*?)```", texto, re.S)
    corpo = m.group(1) if m else texto
    ini = min([i for i in (corpo.find("["), corpo.find("{")) if i >= 0], default=-1)
    if ini < 0:
        raise ValueError("não encontrei JSON na resposta")
    dados, _ = json.JSONDecoder().raw_decode(corpo[ini:])
    if isinstance(dados, dict):
        dados = dados.get("eventos", [])
    if not isinstance(dados, list):
        raise ValueError("o JSON precisa ser uma lista de eventos")
    return dados


def mesclar(existentes: list[dict], novos: list[dict], hoje: date):
    """Valida e acrescenta. Devolve (lista_final, relatorio)."""
    chaves = set()
    for e in existentes:
        try:
            n = normalizar(e)
            chaves.add((n["inicio"], slug(n["nome"])))
        except ValueError:
            pass
    final, rel = list(existentes), {"novos": [], "repetidos": [], "passados": [], "invalidos": []}
    for b in novos:
        try:
            n = normalizar(b)
        except (ValueError, AttributeError) as erro:
            rel["invalidos"].append(str(erro))
            continue
        if n["fim"] < hoje.isoformat():
            rel["passados"].append(n["nome"])
        elif (n["inicio"], slug(n["nome"])) in chaves:
            rel["repetidos"].append(n["nome"])
        else:
            chaves.add((n["inicio"], slug(n["nome"])))
            final.append({**b, "verificado": False})
            rel["novos"].append(n["nome"])
    return final, rel


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    novos = extrair_json(Path(argv[1]).read_text("utf-8"))
    existentes = json.loads(MANUAL.read_text("utf-8")) if MANUAL.exists() else []
    final, rel = mesclar(existentes, novos, date.today())
    MANUAL.write_text(json.dumps(final, ensure_ascii=False, indent=1), "utf-8")
    print(f"Novos: {len(rel['novos'])} | repetidos: {len(rel['repetidos'])} | passados: {len(rel['passados'])} | inválidos: {len(rel['invalidos'])}")
    for x in rel["invalidos"]:
        print("  inválido:", x)
    print("Depois: confira os links e rode  python -m src.coletar")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
