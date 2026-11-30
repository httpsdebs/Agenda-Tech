"""Formato único de evento e validação. Tudo que entra na agenda passa por aqui."""
from __future__ import annotations
import re, unicodedata
from datetime import date

MODALIDADES = {"presencial", "online", "hibrido"}
TIPOS = {"encontro", "conferencia", "hackathon", "workshop", "concurso"}
ZONAS = {"Centro", "Norte", "Sul", "Leste", "Oeste"}
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_HORA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _data(v):
    if v in (None, ""):
        return None
    if not isinstance(v, str) or not _ISO.match(v):
        raise ValueError(f"data inválida: {v!r} (use AAAA-MM-DD)")
    return date.fromisoformat(v).isoformat()


def _hora(v, nome):
    if v in (None, ""):
        return None
    if not isinstance(v, str) or not _HORA.match(v):
        raise ValueError(f"{nome}: horário inválido {v!r} (use HH:MM)")
    return v


def _preco(v, nome):
    if v in (None, ""):
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
        raise ValueError(f"{nome}: preco_min deve ser número >= 0 (em reais)")
    return v


def slug(texto: str) -> str:
    t = unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def normalizar(bruto: dict, fonte: str = "manual") -> dict:
    """Valida um evento e devolve o dicionário limpo. Levanta ValueError se faltar algo essencial."""
    nome = (bruto.get("nome") or "").strip()
    url = (bruto.get("url") or "").strip()
    if not nome:
        raise ValueError("evento sem nome")
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"{nome}: url precisa começar com http(s)")
    inicio = _data(bruto.get("inicio"))
    if not inicio:
        raise ValueError(f"{nome}: sem data de início")
    fim = _data(bruto.get("fim")) or inicio
    if fim < inicio:
        raise ValueError(f"{nome}: fim antes do início")
    mod = bruto.get("modalidade", "presencial")
    if mod not in MODALIDADES:
        raise ValueError(f"{nome}: modalidade {mod!r} inválida")
    tipo = bruto.get("tipo", "encontro")
    if tipo not in TIPOS:
        raise ValueError(f"{nome}: tipo {tipo!r} inválido")
    uf = (bruto.get("uf") or "").upper()
    cidade = (bruto.get("cidade") or "").strip()
    if mod != "online" and tipo != "concurso" and not cidade:
        raise ValueError(f"{nome}: evento presencial/híbrido precisa de cidade")
    hi, hf = _hora(bruto.get("hora_inicio"), nome), _hora(bruto.get("hora_fim"), nome)
    if hi and hf and fim == inicio and hf <= hi:
        raise ValueError(f"{nome}: hora_fim deve ser depois de hora_inicio")
    preco = _preco(bruto.get("preco_min"), nome)
    gratuito = bruto.get("gratuito")
    if gratuito is not None and not isinstance(gratuito, bool):
        raise ValueError(f"{nome}: gratuito deve ser true, false ou null")
    if preco is not None and preco > 0 and gratuito is True:
        raise ValueError(f"{nome}: gratuito=true não combina com preco_min > 0")
    zona = bruto.get("zona") or None
    if zona and (zona not in ZONAS or uf != "SP"):
        raise ValueError(f"{nome}: zona só vale para SP e deve ser uma de {sorted(ZONAS)}")
    return {
        "id": bruto.get("id") or f"{inicio}-{slug(nome)}"[:80],
        "nome": nome, "inicio": inicio, "fim": fim,
        "cidade": cidade, "uf": uf, "zona": zona,
        "modalidade": mod, "tipo": tipo,
        "temas": [t.strip() for t in bruto.get("temas", []) if t.strip()],
        "hora_inicio": hi, "hora_fim": hf,
        "local": (bruto.get("local") or "").strip(),
        "gratuito": gratuito, "preco_min": preco,
        "preco_obs": (bruto.get("preco_obs") or "").strip(),
        "verificado": bruto.get("verificado", True) is not False,
        "url": url, "inscricao_ate": _data(bruto.get("inscricao_ate")),
        "comunidade": (bruto.get("comunidade") or "").strip(),
        "fonte": fonte,
    }
