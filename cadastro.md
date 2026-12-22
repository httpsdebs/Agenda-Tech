# Cadastro de eventos

Consulte a página oficial do organizador e confira as datas, os ingressos e as inscrições.
O recorte inclui encontros presenciais e híbridos em São Paulo, eventos online abertos ao Brasil,
hackathons e provas de concursos de TI. Registre a data da prova e mantenha o prazo de inscrição em outro campo.

## Critérios

- Inclua apenas eventos futuros ou em andamento com uma fonte pública.
- Para informações ausentes, use `null` ou o campo de texto vazio.
- "url" deve ser a página oficial do evento ou da inscrição, não uma matéria de notícia.
- Datas no formato AAAA-MM-DD; horários no formato HH:MM (24h, horário de Brasília).
- Ingresso: "gratuito" = true se a página diz que é gratuito, false se é pago, null se não achou. Se pago e souber o menor valor em reais, coloque em "preco_min" (número). Use "preco_obs" para detalhes (lotes, meia-entrada, "gratuito com inscrição").
- ZONA: para eventos presenciais em São Paulo capital, preencha "zona" com uma destas opções: "Centro", "Norte", "Sul", "Leste" ou "Oeste", conforme o endereço. Registre o nome do lugar ou bairro em "local". Fora da capital, "zona" = null.
- "modalidade": "presencial", "online" ou "hibrido". Evento online: "cidade" = "" e "uf" = "".
- "tipo": "encontro", "conferencia", "hackathon", "workshop" ou "concurso".
- "inscricao_ate": último dia de inscrição, se houver.

## Exemplo de arquivo JSON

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

## Importação

Salve a lista em `resposta.json` e rode os comandos na raiz do projeto.

    python -m src.importar resposta.json
    python -m src.coletar

Os eventos importados aparecem com o selo "a confirmar". Abra cada link, confira data e preço e,
no `fontes/manual.json`, troque `"verificado": false` por `true`.
