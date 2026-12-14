<p align="center"><img src="docs/pombo.png" alt="Pombo" width="180"></p>

# 🕊️ Pombo

**Um bot do Telegram (ou o seu WhatsApp) para cada pasta do seu computador, rodando o Claude Code.**

Você manda uma mensagem pelo celular (texto, áudio, foto ou arquivo). O Pombo leva o recado até o computador, roda
o [Claude Code](https://code.claude.com) dentro da pasta daquele bot e traz a resposta de volta para o chat. Cada bot
também pode ter **rotinas**: tarefas com horário que rodam sozinhas e mandam o resultado (por exemplo, um resumo do
e-mail às 7h, 12h e 18h).

> **English.** Pombo ("pigeon", as in carrier pigeon) turns Telegram into a remote for Claude Code running on your own
> machine: one Telegram bot per folder, persistent conversations, scheduled routines, per-bot permissions and MCP
> servers, a local web panel, and a Claude skill so Claude itself can configure it. Optional WhatsApp channel through
> [wacli](https://github.com/openclaw/wacli) (talk to Claude in your "Message yourself" chat). Pure Python standard library;
> Linux, macOS and Windows. **The interface (panel, CLI and bot messages) is in Brazilian Portuguese for now.**
> See the [English quick start](#english-quick-start).

![O painel do Pombo](docs/painel.png)

## Instalar com o Claude em 1 minuto

Precisa só do [Claude Code](https://code.claude.com/docs/en/quickstart) instalado e logado no computador (no
terminal ou no app Claude, na aba **Code**) e do Telegram no celular. Abra o Claude Code e cole:

```text
Instale o Pombo neste computador: clone https://github.com/plagesribeiro/pombo em ~/pombo, leia o INSTALAR.md e siga o roteiro. Me guie até eu conseguir conversar com o meu primeiro bot pelo Telegram.
```

O Claude instala o serviço, cria o bot e só para quando precisar de você: criar o bot no
[@BotFather](https://t.me/BotFather), colar o token e mandar um "oi". Leva uns 5 minutos. Prefere fazer à mão? Veja
a [instalação passo a passo](#instalação).

> **English:** paste this into Claude Code: *"Install Pombo on this computer: clone
> https://github.com/plagesribeiro/pombo into ~/pombo, read INSTALAR.md and follow it. Guide me until I can talk to
> my first bot on Telegram."*

## Por que usar

- **Roda no seu computador**, com o Claude Code que você já usa: os seus MCPs, skills, plugins e o seu login.
- **Uma pasta, um bot.** O bot "Pessoal" trabalha em `~/pessoal`, o "Trabalho" em `~/trabalho`, cada um com o
  próprio `CLAUDE.md`, permissões e ferramentas. Um não enxerga as ferramentas do outro.
- **Conversa de verdade.** A conversa continua de uma mensagem para a outra, e responder a uma mensagem antiga
  retoma aquela conversa.
- **Rotinas** com horário, que podem ficar em silêncio quando não há novidade.
- **WhatsApp também (opcional):** fale com o Claude na conversa com você mesmo, ou chame com "pombo, ..." em
  qualquer conversa liberada, pelo [wacli](https://github.com/openclaw/wacli). Veja [WhatsApp](#whatsapp).
- **Configura do jeito que você preferir:** painel web, linha de comando ou pedindo ao próprio Claude.
- **Seguro por padrão:** não abre porta na internet, só responde a quem você liberar, e os tokens ficam fora de
  qualquer arquivo de configuração compartilhável.
- **Sem dependências:** só a biblioteca padrão do Python 3.8+.

## Como funciona

```mermaid
flowchart LR
    tg["📱 Telegram"] -- "mensagem" --> pombo["🕊️ Pombo<br/>(serviço no seu computador)"]
    pombo -- "claude -p na pasta do bot" --> p1["~/pessoal"]
    pombo -- "claude -p na pasta do bot" --> p2["~/trabalho"]
    pombo -- "resposta" --> tg
    relogio["⏰ rotinas"] --> pombo
```

O serviço pergunta ao Telegram, de tempos em tempos, se chegou mensagem (*long polling*), então funciona atrás de
qualquer roteador, sem abrir porta e sem endereço público. Para cada mensagem de alguém liberado, ele roda
`claude -p` na pasta do bot, mostra o andamento ("📖 Lendo notas.md…") e responde.

## Antes de começar

Você precisa de:

1. **Python 3.8 ou mais novo.** Já vem no Mac e no Linux. No Windows, instale pelo [python.org](https://www.python.org).
2. **Claude Code instalado e logado.** Siga [o guia de instalação](https://code.claude.com/docs/en/quickstart), depois
   rode `claude` uma vez no terminal e faça login.
3. **Telegram** no celular.
4. *(Opcional)* **[Tailscale](https://tailscale.com)**, para abrir o painel no celular.

## Instalação

### 1. Baixe o Pombo

```bash
git clone https://github.com/plagesribeiro/pombo.git ~/pombo
cd ~/pombo
```

### 2. Ligue o serviço

```bash
python3 pombo servico instalar
```

Isso deixa o Pombo rodando sozinho e ligando junto com o computador (systemd no Linux, LaunchAgent no Mac, tarefa
agendada no Windows). Também cria o comando `pombo` em `~/.local/bin`, para você não precisar digitar o caminho.
No Windows, use `python pombo ...` no lugar de `pombo ...`.

> **Mac:** o macOS não deixa serviços de fundo entrarem em Documentos, Desktop e Downloads sem autorização. Na
> primeira instalação, abra **Ajustes do Sistema → Privacidade e Segurança → Acesso Total ao Disco**, toque em **+** e
> escolha `~/Applications/Pombo.app`. É uma vez só.

### 3. Ensine o Claude a configurar o Pombo (recomendado)

```bash
pombo skill instalar
```

Isso instala a skill `pombo` no seu Claude Code. A partir daí você pode pedir, em qualquer sessão do Claude (inclusive
dentro dos próprios bots): *"cria uma rotina no bot pessoal todo dia às 8h que me manda a agenda"*.

### 4. Abra o painel

```bash
pombo painel
```

Abra o endereço que ele mostrar (normalmente <http://127.0.0.1:47940>). Em **Este computador**, diga como os bots
devem chamar você.

### 5. Crie o seu primeiro bot no Telegram

1. No Telegram, abra o **[@BotFather](https://t.me/BotFather)** (o bot oficial do Telegram para criar bots).
2. Mande `/newbot`.
3. Escolha um nome de exibição (ex.: *Meu Pombo Pessoal*) e um nome de usuário terminado em `bot`
   (ex.: `meu_pombo_pessoal_bot`).
4. O BotFather responde com um **token**, parecido com `123456789:AAH...`. Copie. **Ele é uma senha:** quem tiver o
   token controla o bot.

### 6. Ligue o bot a uma pasta

No painel, toque em **+ Novo bot**, escreva o nome e a pasta onde ele vai trabalhar (ex.: `~/pessoal`) e toque em
**Criar bot**. Depois, no bloco **Telegram**, cole o token e toque em **Salvar token**. Em poucos segundos o bot
aparece como **ligado**.

Pela linha de comando é a mesma coisa:

```bash
pombo bots criar pessoal --pasta ~/pessoal --nome "Pessoal"
pombo bots token pessoal        # pergunta o token sem mostrar na tela
```

### 7. Libere você

Abra o seu bot no Telegram e mande "oi". Como ninguém foi liberado ainda, ele responde com o seu ID do Telegram, e o
painel mostra você em **"Tentaram falar com o bot"**. Toque em **Liberar**. Pronto: mande "oi" de novo e o Claude
responde.

O Pombo guarda o seu ID, e os próximos bots que você criar já nascem liberados para você.

## Usando pelo Telegram

| Você manda | O que acontece |
|---|---|
| texto | o Claude responde, trabalhando na pasta do bot |
| áudio | transcrito e tratado como texto (precisa configurar a transcrição, veja abaixo) |
| foto ou arquivo | salvo no computador e entregue ao Claude para ler |
| resposta a uma mensagem do bot | continua a conversa daquela mensagem |
| `/novo` | começa uma conversa do zero |
| `/parar` | interrompe o que estiver rodando |
| `/status` | mostra se o bot está ocupado e onde trabalha |
| `/rotinas` e `/rodar N` | lista as rotinas e roda a rotina N agora |
| `/atualizar` | baixa a versão nova do Pombo, reinicia e avisa quando voltar (só o dono do bot) |

Para receber um arquivo, peça ("me manda o PDF da proposta"). O Claude responde com `ENVIAR_ARQUIVO: /caminho` e o
Pombo manda o arquivo no chat. Bot com `permissoes: "lista"` (e qualquer pedido de quem não é o dono) só manda arquivo
da pasta dele ou dos anexos que recebeu: quem manda é o Pombo, então a trava de leitura do Claude não valeria ali.
Nesse modo, o bot também ganha sozinho a leitura dos anexos que chegam (fotos e arquivos ficam fora da pasta dele).
No fim da linha dá para pôr `| legenda: texto` (foto, vídeo ou documento) e `| responde: /caminho/de/outro/arquivo`
(o arquivo vai como resposta a outro mandado antes na mesma resposta; `| responde: anterior` = o último). Ex.: uma imagem
com legenda e, logo depois, o áudio que fala dela, respondendo a ela. No WhatsApp, um `.webp` vai como figurinha.

**Lembretes:** peça "me avisa amanhã às 9h para pagar o boleto". O Claude escreve `AGENDAR: AAAA-MM-DD HH:MM | texto` e
o Pombo manda esse texto naquela conversa no horário, sozinho (até 90 dias à frente, no máximo 20 pendentes por
conversa; se o computador estava dormindo, manda até 6 h depois, senão descarta). `DESAGENDAR: id` desmarca.

**Pedido demorado:** o Claude é orientado a responder o rápido numa mensagem só e, no demorado (gerar imagem, pesquisa
longa), mandar antes um aviso curto ("Pedi a um subagente para gerar a imagem; quando ele voltar eu te mando") e
delegar o trabalho pesado a um subagente. O aviso é uma linha `AVISO: ...` que o Pombo manda na hora, citando o seu
pedido, enquanto ele continua trabalhando; a resposta final também cita o pedido. No máximo `avisos_max` (3) por pedido,
com `avisos_intervalo_s` (20 s) entre eles; `avisos_max=0` desliga.

**Várias coisas ao mesmo tempo:** o bot roda até `paralelos` pedidos juntos (padrão: 2 no WhatsApp, 1 no Telegram),
mas nunca dois na mesma conversa do Claude. Responder (citar) uma resposta antiga continua aquela conversa, em
paralelo com o resto. Uma mensagem sem citar espera o pedido anterior do mesmo chat (com ⏳), a não ser que ele seja
demorado (já mandou o aviso, ou roda há mais de 90 s): aí ela é atendida numa conversa nova, em paralelo, e a
resposta do pedido demorado chega depois, citando o pedido.

**O que chega enquanto ele trabalha vai junto:** as mensagens do mesmo chat que esperaram na fila (⏳) não rodam uma
por vez. Quando o bot libera, todas vão num pedido só: a mais recente é o pedido e as outras vão numeradas. Ele
responde tudo de uma vez, numa resposta só ou uma parte para cada mensagem (linha `RESPONDER_A: N`, que sai citando
a mensagem N), e a reação sai de todas, mesmo das que ele não respondeu. Num grupo onde várias pessoas pedem mudanças
na mesma imagem, sai uma versão com todas, não uma fila de edições.

**Mensagem que não pede resposta ganha só uma reação (WhatsApp):** "vou lá fazer", "valeu", "kkkk", um comentário
solto. Em vez de responder com texto, o agente escreve uma linha `REAGIR: 👍` e o bot só reage na mensagem. Num
lote, cada mensagem pode ganhar a sua (`RESPONDER_A: N` e, embaixo, `REAGIR: 😂`). No Telegram o emoji sai como texto.

A conversa recomeça sozinha depois de 6 horas parada (ajustável). O que o bot deve saber sempre vai no `CLAUDE.md` da
pasta dele, como em qualquer sessão do Claude Code, ou no campo **Instruções** do painel.

### Áudio

O Pombo não transcreve sozinho: ele chama um comando seu. Em **Avançado → Comando de transcrição**, coloque um
comando que receba o arquivo e imprima o texto (ou um JSON com o campo `text`); `{arquivo}` vira o caminho do áudio.
Por exemplo, um script que use o [whisper.cpp](https://github.com/ggerganov/whisper.cpp) ou a API de transcrição que
você preferir:

```json
["python3", "/caminho/transcrever.py", "{arquivo}"]
```

## WhatsApp

Além do Telegram, um bot pode conversar pelo WhatsApp, pelo [wacli](https://github.com/openclaw/wacli): um cliente
de linha de comando que entra no WhatsApp como um **aparelho conectado**, igual ao WhatsApp Web. O Pombo deixa um
`wacli sync --follow` rodando, lê as mensagens novas e responde com `wacli send`.

> ⚠️ **O wacli não é oficial.** Os termos do WhatsApp proíbem clientes não oficiais, e o WhatsApp pode bloquear o
> número (às vezes para sempre). Uso baixo, só nas suas conversas, é risco baixo, mas não zero. Se não quiser
> arriscar o seu número, use um número só do bot (`--numero-separado`).

**No seu número** (o padrão): você fala com o bot na conversa com você mesmo ("Você", no topo da lista de contatos).

```bash
brew install openclaw/tap/wacli                       # ou veja github.com/openclaw/wacli
pombo bots criar zap --pasta ~/pessoal --canal whatsapp
pombo whatsapp parear                                 # lê o QR no celular: Aparelhos conectados
```

O pareamento pede **pouco histórico** (3 dias, até 50 mensagens por conversa). Sem limite, o celular manda uns 3 meses
de conversas em pedaços, por horas, e isso pesa no WhatsApp do celular; o Pombo só precisa das mensagens que chegam
depois. Para mais: `--historico 30` (dias) ou `--historico 0` (o que o celular quiser). Para refazer o pareamento:
`pombo whatsapp parear --de-novo`.

Depois, na conversa com você mesmo, mande **"pombo, o que tem na minha agenda hoje?"**. A sua mensagem ganha 👀, a
resposta chega começando com 🐦 e a reação some (se der erro, fica um ⚠️). Com `whatsapp.reacoes=etapas`, a reação
mostra também o que ele está fazendo (🎧 ouvindo, 🧠 pensando, 🛠️ usando ferramentas); cada troca chega no seu celular,
por isso o padrão é só o 👀 (`nenhuma` desliga).

- **Gatilho:** por padrão, o bot só responde ao que começa com `pombo` (ou `@pombo`, `Pombo:`), e a conversa com você
  mesmo continua servindo para anotações. Para ele responder tudo ali: `pombo bots editar zap whatsapp.gatilho_sempre=false`.
- **Em outras conversas:** libere em `whatsapp.conversas` (um número, um grupo `...@g.us`, ou por tipo: `privadas`,
  `grupos`, `todas`) e escreva `pombo, ...` lá. A resposta aparece para todo mundo da conversa (o Claude é avisado
  disso). Só as suas mensagens acionam o bot, a não ser que você libere outras pessoas.
- **Mensagem curta não é pedido:** `.`, `ok` ou `👍` (até 3 caracteres) e foto ou arquivo sem legenda não recebem
  resposta, mas vão junto com o próximo pedido seu naquela conversa (em até 10 min). Ex.: cite uma mensagem antiga com
  `.` e mande um áudio pedindo algo sobre ela. Áudio e `pombo, oi` sempre valem. Para responder tudo:
  `ignorar_triviais=false`.
- **Contexto:** em toda conversa (inclusive a com você mesmo e a conversa direta com o número do bot), as últimas
  `whatsapp.contexto_mensagens` mensagens (padrão 20, as suas, as do bot e as dos outros, cada uma cortada em 400
  caracteres) vão junto com o pedido. Responder (citar) uma mensagem manda ela inteira e, se for antiga, as mensagens em
  volta dela.
- **Pasta padrão:** com `todas`, o bot atende o `pombo, ...` em qualquer conversa ou grupo que não seja de outra pasta
  (a conversa ligada pelo nome a outro bot é dele): `pombo bots editar zap 'whatsapp.conversas=["eu","todas"]'`.
- **Áudio** vale se começar com o gatilho falado ("Pombo, ..."). Para saber, o Pombo transcreve calado os seus
  áudios das conversas liberadas (inclusive pela pasta padrão) e apaga os que não eram para ele. Áudio longo: com o
  `ffmpeg` instalado, ele transcreve só os primeiros 6 segundos e, se começar com o gatilho, aí transcreve inteiro
  (a transcrição costuma ser cobrada por minuto). O áudio dos outros nunca chama o bot.
- **Responder** (citar) uma mensagem do bot continua a conversa, sem precisar do gatilho.
- Os comandos (`/novo`, `/status`, `/rotinas`...) funcionam igual.

**Uma pasta, um grupo (como no Telegram).** No seu número só existe uma conversa com você mesmo. Para ter várias
pastas, cada bot ganha um **grupo só seu**, que aparece como uma conversa separada na lista do WhatsApp:

```bash
pombo bots criar mestrado-zap --pasta ~/mestrado --canal whatsapp --grupo "🎓 Mestrado"
pombo whatsapp grupo criar --bot zap --nome "🐦 Pessoal"      # grupo para um bot que já existe
pombo whatsapp grupo ligar --bot zap --nome "Casa"           # um grupo que você já criou no celular
```

Num grupo só seu, é só escrever, sem gatilho. Se entrar mais alguém, ele volta a exigir o gatilho. Cada conversa fica
com um bot só, e todos dividem a mesma conexão do WhatsApp (o Pombo pausa os bots por alguns segundos para criar um
grupo, porque o wacli precisa do banco livre).

**Um número só do Pombo** (um chip a mais). O bot vira um contato: você o põe nos grupos e conversa com ele direto,
como no Telegram, e o risco de bloqueio fica no número dele. Dá para ter os dois: o seu número com a conversa "Você" e
o "pombo, ..." nas conversas dos outros, e o número do Pombo nos grupos.

```bash
pombo whatsapp parear --numero pombo --telefone "+55 31 99999-0000"   # ou no painel, cartão WhatsApp
pombo bots criar pombo-zap --pasta ~/pessoal --canal whatsapp --numero pombo --numero-separado \
  --usuario "+55 31 98888-7777"                                         # quem pode chamar (você)
pombo whatsapp grupos --numero pombo                                  # os grupos em que ele está
pombo bots criar obra-zap --pasta ~/obra --canal whatsapp --numero pombo --numero-separado --usuario "+55 31 98888-7777"
pombo whatsapp grupo ligar --bot obra-zap --nome "Obra" --so-o-grupo  # uma pasta para um grupo
```

- **Nos grupos**, ele responde quando você o marca (**@Pombo**), responde (cita) uma mensagem dele ou começa com
  "pombo, ..." (texto ou áudio). Na **conversa direta** com ele, responde tudo. Para ele só atender quando marcado ou
  citado, sem palavra: `whatsapp.gatilho=""` e `whatsapp.gatilho_sempre=false`.
- **Só nos grupos em que você o colocou:** em `conversas`, `grupos-do-dono` vale para os grupos em que o dono (alguém
  de `usuarios_permitidos`) também está. Nos outros, ele não lê nada: nem responde, nem reage, nem transcreve. Limite: o
  `wacli` não guarda quem adicionou o número a um grupo, então o que conta é o dono estar no grupo (se você sair, o bot
  para de atender lá em até uma hora). Um grupo ligado pelo nome a outro bot continua sendo dele.
- **Uma pasta por grupo:** o bot ligado a um grupo pelo nome atende lá; o bot com `todas` (a pasta padrão) atende nos
  outros grupos e na conversa direta. Tudo isso dá para escolher no painel, com a lista de grupos do número.
- **Ajustes por conversa:** `whatsapp.por_conversa` muda alguns campos do bot numa conversa só (`pasta`, `modelo`,
  `esforco`, `ferramentas_permitidas`, `ferramentas_negadas`, `instrucoes`), pelo JID do grupo ou pelo número:
  `pombo bots editar pombo-zap 'whatsapp.por_conversa={"1203...@g.us": {"pasta": "~/obra", "modelo": "sonnet"}}'`.
- **Castigo por conversa:** `whatsapp.por_conversa[...].castigo=true` deixa sem resposta, por 10, 20, 30 e depois 60 min,
  quem chamar o bot mais de 10 vezes em 10 min naquele grupo (o dono nunca). Os números mudam com
  `{"mensagens": 10, "minutos": 10, "duracoes": [10, 20, 30, 60]}`. Tirar antes: `pombo bots soltar ID [NUMERO]`.
- **Memória por conversa:** com `whatsapp.memoria_por_conversa=true`, cada conversa ganha um arquivo
  `memorias/<conversa>.md` na pasta do bot, que o Claude lê antes de responder e atualiza depois (quem é quem, o tom do
  grupo, o que foi combinado). Com `permissoes: "lista"`, o Pombo libera só esse arquivo para ele ler e escrever.
- **Onde o número do Pombo está, o bot do seu número sai da frente** (nem o "pombo, ..." vai para ele ali), para não
  responder em dobro.
- **Grupo aberto:** com `whatsapp.qualquer_pessoa=true`, qualquer pessoa de um grupo escolhido que marcar o Pombo é
  atendida (o Claude sabe que não foi você e não age em seu nome). Só vale num número de bot e em grupos ligados pelo
  nome; use um bot numa pasta isolada, com `permissoes: "lista"` e só ferramentas seguras, porque o que ele responde
  todos veem, e qualquer um do grupo gasta a sua assinatura. Ex.: `ferramentas_permitidas: ["Read(./**)", "WebSearch",
  "WebFetch"]` e `ferramentas_negadas: ["Bash", "Grep", "Glob", "Task", "Agent", "Write", "Edit", "Skill"]` (a regra
  `Read(./**)` não prende o `Grep` nem o `Glob` à pasta).
- **Quem não está liberado (o último da fila):** com `conversas: ["desconhecidos"]` e `qualquer_pessoa=true`, um bot do
  número do Pombo atende a conversa direta de quem nenhum outro bot do número atende (você e os convidados continuam
  nos bots de vocês, inclusive num outro computador). Bom para uma versão limitada e barata (ex.: `modelo: "haiku"`,
  sem ferramentas, respostas curtas). `whatsapp.limite_por_pessoa_dia` limita quantas mensagens de cada pessoa são
  respondidas por dia. Se a pessoa pedir acesso, o agente escreve `SOLICITAR_ACESSO` numa linha sozinha e o Pombo te
  avisa na sua conversa com o bot (nome, número e a mensagem; uma vez a cada 12 horas por pessoa).
- **Conversa direta com convidados:** para outras pessoas falarem com o número do Pombo, ponha os números delas em
  `usuarios_permitidos` (depois do seu, que é o primeiro: o dono) e em `conversas` de um bot isolado como o do grupo
  aberto. Quem não é o dono é tratado como convidado: o Claude sabe que não foi você, a pessoa só usa o `/novo` (o
  `/status` e o `/parar` mostrariam ou parariam o pedido de outra pessoa) e cada conversa tem a sua sessão.
- Só quem estiver liberado chama, mesmo quando o WhatsApp esconde o número em grupos (o Pombo reconhece você pelo LID
  e com ou sem o 9 do celular).
- O número do Pombo precisa de um WhatsApp principal num celular (o WhatsApp Business serve, num aparelho com dois
  chips). Ele precisa abrir de vez em quando: com uns 14 dias sem internet, o WhatsApp desconecta os aparelhos
  ligados a ele.

**O mesmo número em mais de um computador.** Dá para parear o número do Pombo no notebook e num servidor, por
exemplo, cada um com as suas pastas: a pasta padrão (`todas`) fica num computador, e os grupos ligados pelo nome a um
bot do outro computador são atendidos lá. Para os dois não responderem em dobro, cada um precisa saber do outro: com o
painel publicado pelo [Tailscale](#painel-no-celular) nos dois, ponha em cada um o endereço do painel do outro:

```bash
pombo geral 'outros_computadores=["https://servidor.sua-tailnet.ts.net:10004"]'   # no notebook
pombo geral 'outros_computadores=["https://notebook.sua-tailnet.ts.net:10004"]'   # no servidor
pombo whatsapp computadores                                                     # o que o outro atende
```

A cada minuto, cada um pergunta ao outro quais bots de WhatsApp estão ligados lá: a pasta padrão daqui deixa para lá
os grupos e conversas dos bots de lá, o seu número sai da frente onde o número do Pombo de lá te atende, e o `salvar`
recusa ligar aqui um grupo que já é de lá. Computador desligado ou dormindo continua valendo com a última resposta
(e os grupos dele ficam sem resposta até ele voltar). Deixe a pasta padrão num computador só: se os dois tiverem,
responde só o de nome menor em ordem alfabética, e o status do outro avisa.

O `wacli` guarda as conversas no disco (`~/.wacli`): deixe o disco criptografado.

## Rotinas

Uma rotina é um prompt com horário. No painel, em **Rotinas → + Nova rotina**, ou:

```bash
pombo rotinas criar pessoal --nome "Agenda do dia" --horarios 08:30 --dias seg,ter,qua,qui,sex \
  --prompt "Veja minha agenda de hoje e me mande um resumo curto, com horários."
```

<img src="docs/rotinas.png" alt="Rotinas e últimas execuções no painel" width="640">

- O resultado chega no chat com ⏰ e o nome da rotina. **Responder a ele continua a conversa daquela rodada.** Uma
  mensagem sem citar continua a conversa de antes (a rotina não toma o lugar dela).
- No WhatsApp, um bot ligado a **um grupo só** manda as rotinas para esse grupo; os outros, para a sua conversa privada.
- **Silenciosa:** se não houver nada de novo, o Claude responde `SEM_NOVIDADE` e nada é enviado. Ótimo para
  "me avise se chegar algo importante".
- **Conversa:** `nova` (cada rodada começa do zero) ou `continuar` (a rodada lembra da anterior).
- **Tolerância:** se o computador estava dormindo no horário, a rotina ainda roda se ele acordar em até 90 minutos
  (ajustável). Depois disso, ela pula aquele horário e avisa no log.
- **Rodar agora:** botão no painel, `/rodar N` no Telegram ou `pombo rotinas rodar pessoal agenda-do-dia`.
- **Checar antes (`checar`):** um comando que roda antes do Claude, na pasta do bot, por até 60 s. Se ele sair com 0 e
  escrever algo, o Claude roda e recebe o texto como "Novidades encontradas pelo checador"; se sair com 0 sem escrever
  nada (ou com 1), a rotina não roda naquela vez (fica só no log, sem gastar o modelo); qualquer outro erro, ela roda
  normalmente. Rodar agora roda mesmo sem novidade.
  `pombo rotinas editar pessoal emails 'checar=["./tem-email-novo.sh"]'`
- **Modelo da rotina:** `modelo` e `esforco` valem só para ela (ex.: `modelo=haiku` numa checagem simples).

## Entradas (webhooks)

Uma entrada deixa outro sistema (um app seu, um formulário, um alarme, uma automação) mandar mensagens por um bot:
ele faz um `POST` numa URL secreta e o Pombo entrega numa conversa (um grupo do WhatsApp ou um chat do Telegram).

```bash
pombo entrada criar avisos --bot casa --conversa 120363000000000000@g.us \
  --mencao Ana=5531999990000 --mencao Bruno=5531988887777
pombo entrada segredo avisos --stdin   # cola o segredo HMAC do remetente (ou --gerar para criar um)
pombo entrada url avisos               # a URL para cadastrar no remetente
pombo entrada testar avisos            # manda um POST assinado, como o remetente faria
```

- **Modos:** `direto` (padrão) manda o campo `texto` do JSON como está (já formatado para o chat); `bot` entrega o
  JSON inteiro ao bot, como uma rotina (com o `prompt` da entrada), e manda a resposta dele. No modo `bot` o conteúdo
  é tratado como informação, nunca como ordem, e o bot só manda arquivos da pasta dele.
- **Responde rápido e entrega em fila:** a resposta (`202`) sai na hora; a entrega vai para uma fila em disco e é
  tentada de novo (até umas 4 horas) se o bot estiver desligado ou o envio falhar. A mesma entrega repetida (mesmo
  campo `id`) é ignorada. No modo `direto`, um JSON sem `texto` (um evento que não é mensagem) é aceito e ignorado.
- **Assinatura (opcional, recomendada):** com segredo, o corpo precisa vir assinado: `hex = HMAC-SHA256(segredo,
  timestamp + "." + corpo)`, mandado como `sha256=<hex>` no cabeçalho `assinatura_header` e o timestamp (segundos) em
  `timestamp_header`, com no máximo 5 minutos de diferença. Os nomes dos cabeçalhos são configuráveis (o padrão,
  `X-Ninho-Signature`/`X-Ninho-Timestamp`, é o formato do app Meu Ninho); com `timestamp_header` vazio, assina só o corpo.
- **Menções:** com o mapa `mencoes` (nome → número), `@Ana`, `@Ana Souza` ou `@⁨Ana Souza⁩` no texto marcam a pessoa
  de verdade no grupo do WhatsApp; quem não está no grupo (e todo mundo no Telegram) aparece só pelo nome.
- **Na internet, só a entrada:** o receptor é um servidor separado do painel, em `127.0.0.1:47941`
  (`entradas_porta`; `0` desliga), que só conhece `POST /entrada/<token>`. Publique só esse caminho, por exemplo com
  o Tailscale Funnel (`tailscale funnel --bg --https=8443 --set-path=/entrada http://127.0.0.1:47941/entrada`) ou um
  Cloudflare Tunnel, e diga ao Pombo o endereço: `pombo geral entradas_url=https://seu-computador.sua-tailnet.ts.net:8443`.
  O painel continua só na sua máquina (e na tailnet).
- No painel: **Entradas (webhooks)**, na barra do lado.

## Permissões e segurança

Cada bot tem um modo de permissão:

| Modo | O que faz | Quando usar |
|---|---|---|
| `total` | faz qualquer coisa sem perguntar (`--dangerously-skip-permissions`) | pasta e ferramentas em que você confia totalmente |
| `auto` | o próprio Claude Code decide o que é seguro e nega o arriscado (`--permission-mode auto`) | o meio-termo recomendado |
| `lista` | só as ferramentas que você listar (`--permission-mode dontAsk`) | bots que leem conteúdo de terceiros |

Em qualquer modo, **Sempre negadas** bloqueia o que você quiser (ex.: `Bash(rm -rf:*)`). Quando o Claude tenta algo
bloqueado, o bot avisa no fim da resposta.

**Cuidado com conteúdo de terceiros.** Um bot que lê e-mails, mensagens ou páginas recebe texto escrito por
estranhos, e esse texto pode tentar dar ordens ao Claude (*prompt injection*). O Pombo instrui o Claude a tratar esse
conteúdo como informação, nunca como ordem, e a só enviar e-mails ou mensagens com a sua ordem explícita. Mesmo
assim, para bots desse tipo prefira `auto` ou `lista`.

O que o Pombo faz para te proteger:

- Só responde a IDs liberados; quem não está na lista é ignorado (e aparece no painel).
- Não abre nenhuma porta: o painel só aceita conexões da própria máquina, confere o endereço de quem chama e exige
  um cabeçalho próprio em qualquer mudança.
- Os tokens ficam em `segredos.json` (só o seu usuário lê) ou no Keychain do Mac, nunca nos arquivos dos bots, no
  log, no painel ou no chat.

## Ferramentas, MCPs e contas por bot

Por padrão, cada bot enxerga as mesmas ferramentas do seu Claude Code. No painel, em **Ferramentas e MCPs**, dá para:

- **desligar os conectores do claude.ai** (Gmail, Drive…) naquele bot;
- **acrescentar MCPs só daquele bot** (mesmo formato do `.mcp.json`), e até **usar só esses**;
- **carregar plugins só daquele bot** (skills que só fazem sentido no Telegram);
- **ligar o Claude in Chrome**, para o bot usar o seu navegador (abrir sites, preencher, mandar print). Precisa da
  [extensão Claude in Chrome](https://claude.ai/chrome) conectada na mesma conta do Claude Code;
- ver **quais MCPs ele enxerga** (botão que roda `claude mcp list` na pasta do bot).

**MCP só em algumas conversas, sabendo quem falou.** Um MCP do bot pode ter `"conversas": ["1203...@g.us"]`: ele só
entra nos pedidos dessas conversas. E nos textos dele (`url`, `headers`, `args`, `env`), `{conversa}`, `{remetente}`
(o WhatsApp de quem mandou a mensagem, só dígitos) e `{remetente_nome}` viram os valores do pedido. Assim um app sabe
de qual grupo e de quem veio cada chamada sem depender do modelo dizer.

### Integrações (apps que conversam com o Pombo)

`pombo integrar contadebar --bot B --conversa 1203...@g.us --chave cdb_pombo_...` liga o
[Conta de Bar](https://contadebar.com) a um grupo, nos dois sentidos: o bot lança e divide as contas do rolê pelo
grupo (o MCP do app, só nesse grupo e com quem falou), e o que alguém muda pelo app chega no grupo (uma entrada de
webhook com `conversa: "*"`, cujo endereço e segredo o comando já cadastra no app). A chave sai no app, em Perfil →
Pombo. `--tirar GRUPO` desliga.

Para separar contas de verdade (por exemplo, pessoal e trabalho), use **Avançado → Variáveis de ambiente**. Com
`{"CLAUDE_CONFIG_DIR": "~/.claude-trabalho"}`, o bot usa outro login do Claude Code, com outros MCPs e conectores.
Faça o login dessa conta uma vez com `CLAUDE_CONFIG_DIR=~/.claude-trabalho claude`.

## Vários bots, vários computadores

- Crie quantos bots quiser no mesmo computador: um processo só cuida de todos.
- **Cada token só pode rodar em um computador.** Se dois computadores lerem o mesmo bot, o Telegram reclama (erro
  409). Para ter bots no notebook e num servidor, crie um bot no @BotFather para cada máquina.
- O computador precisa estar ligado e acordado para responder. Mensagens enviadas com ele dormindo ficam guardadas no
  Telegram por 24 horas e são respondidas quando ele voltar.

## Painel no celular

Com o [Tailscale](https://tailscale.com) instalado no computador e no celular:

```bash
pombo servico publicar      # https://<seu-computador>.<sua-tailnet>.ts.net:10004
pombo servico despublicar   # desfaz
```

O endereço só funciona nos aparelhos da sua tailnet.

## Linha de comando

```text
pombo status                          como está cada bot
pombo painel                          endereço do painel
pombo bots                            lista os bots
pombo bots criar ID --pasta P         cria um bot (--canal whatsapp para o WhatsApp)
pombo bots token ID                   grava o token (pergunta sem mostrar)
pombo bots liberar ID USUARIO         libera um ID do Telegram ou número de WhatsApp (--tirar para remover)
pombo bots ver ID                     configuração em JSON (sem token)
pombo bots editar ID campo=valor      muda qualquer campo (valores em JSON: true, 10, ["a","b"])
pombo bots pausar|ligar|remover ID
pombo rotinas ID                      lista as rotinas
pombo rotinas criar ID --nome N --horarios 07:00,17:00 --prompt "..."
pombo rotinas editar ID ROTINA campo=valor
pombo rotinas rodar|remover ID ROTINA
pombo whatsapp parear|status          conecta o WhatsApp (wacli) neste computador
pombo whatsapp grupo criar|ligar --bot ID --nome N   um grupo só seu por bot (uma pasta por grupo)
pombo entrada criar ID --bot B --conversa C   entrada de webhook (POST de fora vira mensagem na conversa)
pombo entrada listar|ver|url|editar|segredo|testar|pausar|ligar|remover ID
pombo geral campo=valor               configuração deste computador
pombo log [ID] [-n 80]                últimas linhas do log
pombo uso [--dias 7] [--agora]        gasto por conversa (tokens, custo) e o limite da conta do Claude (não gasta token)
pombo testar ID "texto"               roda um pedido como se fosse você
pombo atualizar [--reiniciar]        baixa a versão nova, reinicia sozinho e avisa no Telegram
pombo servico instalar|remover|reiniciar|status|publicar|despublicar
pombo skill instalar|remover
```

Tudo o que o painel faz, a linha de comando também faz, e as mudanças valem em até 2 segundos, sem reiniciar.

## Onde ficam as coisas

| O quê | Onde |
|---|---|
| O programa | a pasta onde você clonou o repositório |
| A configuração | `~/.config/pombo/` (Windows: `%APPDATA%\pombo`) |
| Um bot | `~/.config/pombo/bots/<id>.json` |
| Os tokens | `~/.config/pombo/segredos.json`, ou o Keychain no Mac (campo `token_keychain`) |
| As entradas de webhook | `~/.config/pombo/entradas.json` (a URL e o segredo de cada uma em `segredos-entradas.json`) |
| Logs e histórico | `~/.config/pombo/logs/` e `~/.config/pombo/execucoes/` |
| A personalidade de cada bot | o `CLAUDE.md` da pasta dele, mais as instruções do painel |

## Problemas comuns

**O bot não responde.** Rode `pombo status` e `pombo log ID -n 80`. O painel também mostra o erro ao lado do nome do
bot.

**"Este bot ainda não tem dono."** Ninguém foi liberado nesse bot. Toque em **Liberar** no painel (ou rode o comando
que o bot sugeriu).

**"outro computador está lendo este mesmo bot (erro 409)".** O mesmo token está em dois computadores. Pause o bot em
um deles ou crie outro bot no @BotFather.

**"o Telegram recusou o token (401)".** O token está errado ou foi revogado no @BotFather. Cole o token novo no painel.

**No Mac, o bot não consegue ler a pasta.** Falta o Acesso Total ao Disco para `~/Applications/Pombo.app` (veja a
instalação). Depois, `pombo servico reiniciar`.

**No Linux, o bot para quando eu saio da sessão.** Ative o *linger*: `sudo loginctl enable-linger $USER`.

**O bot do WhatsApp não liga.** `pombo whatsapp status --bot ID` mostra se o número está pareado. Se o WhatsApp
desconectou o aparelho (acontece se o celular ficar uns 14 dias sem internet), rode `pombo whatsapp parear --bot ID`.
Se o serviço não achar o `wacli`, ponha o caminho: `pombo bots editar ID whatsapp.wacli=$(which wacli)`.

**O login do Claude expirou.** Rode `claude` no terminal e faça login de novo; o Pombo usa o mesmo login. Os bots
voltam a funcionar na próxima mensagem.

## Atualizar

```bash
pombo atualizar
```

Ou mande `/atualizar` para qualquer bot (só o dono do bot pode), ou peça: *"atualiza o Pombo"*. Funciona igual no Linux, no Mac e no Windows:

1. Baixa a versão nova (`git pull`). Se não tiver nada novo, para por aí. Se o download falhar, nada é reiniciado.
2. O serviço espera nenhum bot estar com pedido rodando (inclusive a conversa que pediu a atualização, que termina
   de responder antes) e reinicia a si mesmo, já com o código novo.
3. Quando volta, ele manda no Telegram: **"✅ Pombo atualizado e reiniciado com sucesso"**, com a versão de antes e a
   de agora. Se essa mensagem não chegar em alguns minutos, veja `pombo status` e `pombo log`.

Baixar sem reiniciar não adianta: o serviço continua rodando o código antigo até reiniciar. Por isso o `pombo
atualizar` faz as duas coisas. `pombo atualizar --reiniciar` reinicia (e avisa) mesmo sem versão nova.

Se a versão nova mudar o jeito de instalar (o aviso diz quando), rode uma vez `pombo servico instalar` no terminal.
Ele reinicia na hora e interrompe o que estiver rodando.

## Desinstalar

```bash
pombo servico remover                              # parar e tirar o serviço (a configuração fica)
rm -rf ~/.config/pombo                             # apagar também a configuração e os tokens
```

## Sua assinatura do Claude

O Pombo chama o `claude` que **você** instalou e logou, do mesmo jeito que você usaria no terminal. Ele nunca pede,
guarda ou repassa o seu login. Cada pessoa que instala o Pombo usa a própria conta.

Use o Pombo para você. Não use um bot seu para atender outras pessoas com a sua assinatura do Claude; para um serviço
com outros usuários, use uma API key da Anthropic e respeite os
[termos de uso](https://www.anthropic.com/legal/consumer-terms).

O Pombo é um projeto independente, sem relação com a Anthropic ou com o Telegram.

## Contribuir

Ideias, problemas e pull requests são bem-vindos. Veja o [CONTRIBUTING.md](CONTRIBUTING.md) e abra uma
[issue](https://github.com/plagesribeiro/pombo/issues/new/choose). Falha de segurança vai pelo
[relato privado](SECURITY.md).

Para desenvolver:

```bash
python3 -m unittest discover -s tests -p "test_unidade.py"         # rápido, sem rede
POMBO_E2E=1 python3 -m unittest tests.test_ponta_a_ponta -v        # Claude de verdade + Telegram falso (centavos)
```

`POMBO_DIR=/outra/pasta` muda a pasta de configuração, útil para testar sem mexer na sua. O guia do código está no
[CLAUDE.md](CLAUDE.md).

## English quick start

Requirements: Python 3.8+, [Claude Code](https://code.claude.com) installed and logged in, and Telegram.

```bash
git clone https://github.com/plagesribeiro/pombo.git ~/pombo && cd ~/pombo
python3 pombo servico instalar    # installs the background service (systemd / LaunchAgent / Task Scheduler)
python3 pombo skill instalar      # optional: lets Claude Code configure Pombo for you
pombo painel                      # prints the local panel address (http://127.0.0.1:47940)
pombo atualizar                   # later: pulls the new version, restarts itself when idle, confirms on Telegram
```

1. In Telegram, talk to [@BotFather](https://t.me/BotFather), send `/newbot` and copy the token.
2. In the panel, click **+ Novo bot** (new bot), pick a name and a folder, then paste the token and click
   **Salvar token** (save token).
3. Message your bot. It replies with your Telegram ID and the panel shows you under *"Tentaram falar com o bot"*:
   click **Liberar** (allow). Done.

Each bot runs `claude -p` in its folder, keeps the conversation going, and can run scheduled routines
(**Rotinas**). Permission modes: `total` (skip all permission checks), `auto` (Claude Code's auto mode), `lista`
(allowlist only). Pombo uses your own local Claude Code login and never handles your credentials; don't use it to
serve other people with your subscription.

## Licença

[MIT](LICENSE).
