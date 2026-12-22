# Agenda Tech

Agenda de eventos de tecnologia em São Paulo e online no Brasil.

## O que faz

- Filtra eventos presenciais por zona de São Paulo.
- Exibe prazos de inscrição, horários e informações sobre ingressos.
- Gera um arquivo de calendário no navegador.

## Interação

Escolha uma modalidade, tipo ou tema. A lista anterior se recolhe em direção aos filtros e as novas fichas aparecem em sequência. A busca por texto continua imediata.

## Tecnologias

Python, JavaScript, HTML, CSS e GitHub Actions.

## Como abrir ou rodar

Execute `python3 -m http.server 8000 --directory docs` na raiz e abra http://localhost:8000.

### Como funciona
1. `fontes/manual.json`: eventos cadastrados à mão, sempre com o link da página oficial do organizador.
2. `fontes/feeds.json`: comunidades que publicam calendário `.ics`; o coletor lê esses feeds toda segunda.
3. `python -m src.coletar` valida tudo (`src/modelo.py`), tira repetidos e eventos passados e escreve `docs/data/eventos.json`.
4. `docs/index.html` é a página (GitHub Pages, entrada na raiz e conteúdo em `/docs`). O botão de calendário gera o `.ics` no próprio navegador.

### Acontecendo agora, horário e ingresso
- A página usa o horário de Brasília. Evento de um dia com `hora_inicio` e `hora_fim` mostra "Hoje às 19:00", depois "Acontecendo agora · termina às 18:00" (com a bolinha pulsando) e "Terminou hoje". Sem horário, mostra "Acontecendo agora · hoje". Eventos com mais de 7 dias aparecem como "Em andamento · até dd/mm", sem a bolinha. A tela se atualiza sozinha a cada minuto.
- Ingresso: `gratuito` (true, false ou null = não sei), `preco_min` (em reais) e `preco_obs` (lotes, meia-entrada). Na página: "Gratuito", "A partir de R$ 120", "Pago" ou "Ingresso: conferir".
- `zona` (Centro, Norte, Sul, Leste, Oeste, só para SP) e `local` (bairro ou nome do lugar).
- `verificado`: tudo que veio de pesquisa fica `false` e a página mostra "Não verificado" até você conferir o link oficial.

### Pesquisa com o Gemini
1. Abra `prompts/gemini_buscar_eventos.md`, copie o prompt (troque as datas) e cole no Gemini com a pesquisa do Google ligada.
2. Salve a resposta em `resposta.json`.
3. `python -m src.importar resposta.json` valida, ignora repetidos, passados e inválidos, e acrescenta tudo em `fontes/manual.json` como "Não verificado".
4. Confira os links, troque `verificado` para `true` e rode `python -m src.coletar`.

### Como adicionar um evento
Copie o formato de `fontes/manual.exemplo.json` para `fontes/manual.json`. Campos obrigatórios: `nome`, `inicio` (AAAA-MM-DD), `url`; presencial/híbrido também pede `cidade` e `uf`. `zona` (Centro, Norte, Sul, Leste, Oeste) só vale para SP. Dado inválido é ignorado e aparece como AVISO no log, sem derrubar a agenda.

### Publicar
1. Crie o repositório e envie estes arquivos.
2. Settings > Pages > branch `main`, entrada na raiz e conteúdo em `/docs`.
3. Preencha `fontes/manual.json` (enquanto estiver vazio, a página mostra os eventos de exemplo, com aviso).
4. Actions > "Atualizar agenda" > Run workflow.

### Testes
`pip install pytest && python -m pytest -q` (21 testes: validação, leitor de .ics, repetidos, feed fora do ar).

### Limites
- Não há raspagem de sites: só cadastro manual e feeds `.ics` públicos. Confira datas e preços no site do evento.
- O leitor de `.ics` é mínimo (não trata eventos recorrentes `RRULE`).
- A coleta de feeds reais ainda não foi testada contra um calendário de verdade; o primeiro ajuste pode vir da primeira execução no Actions.

## Fontes e créditos

Inspirada na lista [agenda-tech-brasil](https://github.com/agenda-tech-brasil/agenda-tech-brasil), usada só como **referência de formato**. Nenhum dado dela é copiado: ela não declara licença de reuso.

## Decisões de projeto

Tema visual: chuva de meteoros, bem contida (poucas estrelas, meteoros raros saindo de um mesmo ponto, o radiante). Fonte: Fraunces + Hanken Grotesk + IBM Plex Mono. Estrutura: filtros em coluna lateral e eventos em quadro de linhas, em vez de cartões. Cada projeto do portfólio ganha tema, fonte e estrutura próprios.

## Licença

Licença a definir.
