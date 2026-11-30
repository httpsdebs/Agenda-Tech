import json
from datetime import date
import pytest
from src import ical
from src.modelo import normalizar
from src.coletar import montar, deduplicar

BASE = {"nome": "Meetup X", "inicio": "2027-03-01", "cidade": "São Paulo", "uf": "SP", "url": "https://x.org"}

def test_normaliza_com_padroes():
    e = normalizar(BASE)
    assert e["fim"] == "2027-03-01" and e["modalidade"] == "presencial" and e["id"].startswith("2027-03-01-meetup-x")

@pytest.mark.parametrize("mudanca", [
    {"nome": ""}, {"url": "ftp://x"}, {"inicio": "01/03/2027"}, {"fim": "2027-02-01"},
    {"modalidade": "nuvem"}, {"tipo": "festa"}, {"cidade": ""}, {"zona": "Norte", "uf": "RJ"}, {"zona": "Meio"},
])
def test_rejeita_invalidos(mudanca):
    with pytest.raises(ValueError):
        normalizar({**BASE, **mudanca})

def test_concurso_nao_precisa_cidade():
    assert normalizar({**BASE, "cidade": "", "uf": "GO", "tipo": "concurso"})["uf"] == "GO"

def test_online_nao_precisa_cidade():
    assert normalizar({**BASE, "cidade": "", "uf": "", "modalidade": "online"})["cidade"] == ""

ICS = "BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nSUMMARY:Encontro\\, de dados\r\nDTSTART;VALUE=DATE:20270310\r\nDTEND;VALUE=DATE:20270312\r\nURL:https://ev.org/1\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nSUMMARY:Linha longa\r\n  dobrada\r\nDTSTART:20270401T190000Z\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"

def test_ical_dia_inteiro_e_dobra():
    a, b = ical.ler(ICS)
    assert a["nome"] == "Encontro, de dados" and a["inicio"] == "2027-03-10" and a["fim"] == "2027-03-11"
    assert b["nome"] == "Linha longa dobrada" and b["inicio"] == "2027-04-01"

def test_dedup_prefere_manual():
    m = normalizar({**BASE, "nome": "Meetup  X "}, fonte="manual")
    f = normalizar(BASE, fonte="feed:a")
    assert deduplicar([f, m])[0]["fonte"] == "manual" and len(deduplicar([f, m])) == 1

def test_montar_filtra_passados_e_tolera_feed_quebrado():
    antigo = {**BASE, "nome": "Velho", "inicio": "2020-01-01"}
    def baixador(url):
        raise OSError("fora do ar")
    p, avisos = montar([BASE, antigo, {"nome": "sem url"}], [{"nome": "F", "url": "https://f/x.ics"}], date(2027, 1, 1), baixador)
    assert [e["nome"] for e in p["eventos"]] == ["Meetup X"]
    assert any("sem url" in a for a in avisos) and any("feed" in a for a in avisos)

def test_feed_aplica_padroes():
    def baixador(url):
        return ICS
    feed = {"nome": "Comunidade", "url": "https://f/x.ics", "cidade": "Campinas", "uf": "SP", "temas": ["Dados"]}
    p, _ = montar([], [feed], date(2027, 1, 1), baixador)
    assert p["eventos"][0]["cidade"] == "Campinas" and p["eventos"][0]["comunidade"] == "Comunidade"

def test_manual_json_e_agenda_publicada_sao_validos():
    with open("fontes/manual.json", encoding="utf-8") as f:
        for e in json.load(f):
            normalizar(e)
    with open("docs/data/eventos.json", encoding="utf-8") as f:
        d = json.load(f)
    assert len(d["eventos"]) >= 1
    for e in d["eventos"]:
        normalizar(e, fonte=e["fonte"])


# ---- horário, ingresso e importação ----
from src.importar import extrair_json, mesclar

def test_horario_e_preco_validos_e_invalidos():
    e = normalizar({**BASE, "hora_inicio": "09:00", "hora_fim": "18:30", "preco_min": 49.9, "gratuito": False})
    assert e["hora_inicio"] == "09:00" and e["preco_min"] == 49.9 and e["gratuito"] is False
    assert normalizar(BASE)["gratuito"] is None  # desconhecido não vira "pago"
    for ruim in ({"hora_inicio": "9h"}, {"hora_inicio": "10:00", "hora_fim": "09:00"},
                 {"preco_min": -1}, {"gratuito": "sim"}, {"gratuito": True, "preco_min": 50}):
        with pytest.raises(ValueError):
            normalizar({**BASE, **ruim})

def test_extrair_json_com_cerca_e_texto():
    resp = 'Aqui está:\n```json\n{"eventos": [{"nome": "A"}]}\n```\nBoa sorte!'
    assert extrair_json(resp) == [{"nome": "A"}]
    assert extrair_json('[{"nome": "B"}]') == [{"nome": "B"}]
    with pytest.raises(ValueError):
        extrair_json("não achei nada")

def test_importar_marca_nao_verificado_e_ignora_repetidos_passados_invalidos():
    existentes = [{**BASE, "verificado": True}]
    novos = [BASE, {**BASE, "nome": "Novo", "zona": "Sul"},
             {**BASE, "nome": "Velho", "inicio": "2020-01-01"}, {"nome": "sem data", "url": "https://x.org"}]
    final, rel = mesclar(existentes, novos, date(2027, 1, 1))
    assert rel["novos"] == ["Novo"] and rel["repetidos"] == ["Meetup X"] and rel["passados"] == ["Velho"] and len(rel["invalidos"]) == 1
    assert final[-1]["verificado"] is False and len(final) == 2


def test_coletar_escreve_js_igual_ao_json(tmp_path, monkeypatch):
    from src import coletar
    (tmp_path / "fontes").mkdir(); (tmp_path / "docs" / "data").mkdir(parents=True)
    (tmp_path / "fontes" / "manual.json").write_text(json.dumps([{**BASE, "inicio": "2999-01-01"}]), "utf-8")
    (tmp_path / "fontes" / "feeds.json").write_text("[]", "utf-8")
    monkeypatch.setattr(coletar, "RAIZ", tmp_path)
    assert coletar.main() == 0
    js = (tmp_path / "docs" / "data" / "eventos.js").read_text("utf-8")
    assert js.startswith("window.EVENTOS=") and json.loads(js[len("window.EVENTOS="):].rstrip(";\n")) == json.loads((tmp_path / "docs" / "data" / "eventos.json").read_text("utf-8"))
