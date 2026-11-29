"""Leitor mínimo de iCalendar (.ics) para feeds de comunidades. Só lê, não depende de pacote externo."""
from __future__ import annotations
import re


def _desdobrar(texto: str):
    linhas = []
    for l in texto.replace("\r\n", "\n").split("\n"):
        if l[:1] in (" ", "\t") and linhas:
            linhas[-1] += l[1:]
        else:
            linhas.append(l)
    return linhas


def _valor(s: str) -> str:
    return s.replace("\\n", "\n").replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\")


def _dia(v: str):
    m = re.match(r"(\d{4})(\d{2})(\d{2})", v)
    return f"{m[1]}-{m[2]}-{m[3]}" if m else None


def ler(texto: str) -> list[dict]:
    """Devolve eventos brutos {nome, inicio, fim, url, local}. Fim em evento de dia inteiro é exclusivo no .ics."""
    out, atual = [], None
    for l in _desdobrar(texto):
        if l == "BEGIN:VEVENT":
            atual = {}
        elif l == "END:VEVENT" and atual is not None:
            if atual.get("nome") and atual.get("inicio"):
                out.append(atual)
            atual = None
        elif atual is not None and ":" in l:
            chave, v = l.split(":", 1)
            base = chave.split(";")[0].upper()
            if base == "SUMMARY":
                atual["nome"] = _valor(v).strip()
            elif base == "DTSTART":
                atual["inicio"] = _dia(v)
            elif base == "DTEND":
                d = _dia(v)
                atual["fim"] = d
                atual["fim_dia_inteiro"] = "VALUE=DATE" in chave.upper()
            elif base == "URL":
                atual["url"] = v.strip()
            elif base == "LOCATION":
                atual["local"] = _valor(v).strip()
    from datetime import date, timedelta
    for e in out:
        if e.get("fim_dia_inteiro") and e.get("fim"):
            d = date.fromisoformat(e["fim"]) - timedelta(days=1)
            e["fim"] = max(d.isoformat(), e["inicio"])
        e.pop("fim_dia_inteiro", None)
    return out
