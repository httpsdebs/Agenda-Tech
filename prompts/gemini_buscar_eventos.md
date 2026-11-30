# Prompt para o Gemini (copie tudo abaixo da linha)

Use a pesquisa do Google. Hoje é [COLOQUE A DATA DE HOJE].

Preciso de uma lista de eventos de TECNOLOGIA que ainda vão acontecer, para uma agenda. Cubra:
1. Eventos presenciais ou híbridos na cidade de São Paulo e região metropolitana (meetups, conferências, workshops, feiras, hackathons).
2. Eventos ONLINE abertos ao Brasil todo.
3. Hackathons e maratonas de programação no Brasil (presenciais ou online).
4. Provas de concursos públicos com cargos de TI (use a data da prova).
5. Eventos de educação e carreira em tecnologia.

Temas: desenvolvimento, dados, IA, nuvem, segurança, carreira, educação em tecnologia.
Período: de hoje até [DATA FINAL, ex.: 6 meses à frente].

REGRAS (importante):
- Só inclua evento com página oficial que você realmente encontrou. NUNCA invente evento, data, preço ou link.
- Se não souber um campo, use null (ou "" para texto). Não chute.
- "url" deve ser a página oficial do evento ou da inscrição, não uma matéria de notícia.
- Datas no formato AAAA-MM-DD; horários no formato HH:MM (24h, horário de Brasília).
- Ingresso: "gratuito" = true se a página diz que é gratuito, false se é pago, null se não achou. Se pago e souber o menor valor em reais, coloque em "preco_min" (número). Use "preco_obs" para detalhes (lotes, meia-entrada, "gratuito com inscrição").
- ZONA: para eventos presenciais em São Paulo capital, preencha "zona" com UMA destas opções: "Centro", "Norte", "Sul", "Leste" ou "Oeste", de acordo com o endereço do local (e coloque o nome do local/bairro em "local"). Fora da capital, "zona" = null.
- "modalidade": "presencial", "online" ou "hibrido". Evento online: "cidade" = "" e "uf" = "".
- "tipo": "encontro", "conferencia", "hackathon", "workshop" ou "concurso".
- "inscricao_ate": último dia de inscrição, se houver.

Responda SOMENTE com JSON válido, sem comentários, neste formato (uma lista):

```json
[
  {
    "nome": "Nome do evento",
    "inicio": "2027-02-20",
    "fim": "2027-02-20",
    "hora_inicio": "09:00",
    "hora_fim": "18:00",
    "cidade": "São Paulo",
    "uf": "SP",
    "zona": "Oeste",
    "local": "Nome do local ou bairro",
    "modalidade": "presencial",
    "tipo": "conferencia",
    "temas": ["Python", "Dados"],
    "gratuito": false,
    "preco_min": 120,
    "preco_obs": "Meia-entrada; lote 1 até 31/01",
    "url": "https://pagina-oficial-do-evento",
    "inscricao_ate": "2027-02-15",
    "comunidade": "Nome do organizador"
  }
]
```

# Depois
Salve a resposta do Gemini num arquivo, por exemplo `resposta.json`, e rode:

    python -m src.importar resposta.json
    python -m src.coletar

Os eventos importados aparecem com o selo "Não verificado". Abra cada link, confira data e preço e,
no `fontes/manual.json`, troque `"verificado": false` por `true`.
