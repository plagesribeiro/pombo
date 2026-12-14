---
name: pombo
description: Use para ver ou mudar os bots do Pombo, os bots do Telegram (ou do WhatsApp, pelo wacli) que rodam o Claude Code neste computador - criar ou remover um bot, trocar a pasta, o token, quem pode falar com ele, permissões, MCPs, instruções, conversas e gatilho do WhatsApp, criar, mudar, pausar ou rodar rotinas agendadas ("todo dia às 8h me manda...") e entradas de webhook (um sistema de fora manda um POST e a mensagem chega num grupo). Gatilhos - "webhook", "entrada", "URL para o app mandar mensagem no grupo", "cria um bot", "bot no WhatsApp", "muda o horário da rotina", "adiciona uma rotina", "pausa o bot", "libera a Ana no bot", "por que o bot não respondeu", "qual o status dos bots", "atualiza o pombo", "pombo".
---

# Configurar o Pombo

O Pombo liga um bot do Telegram (ou o WhatsApp, pelo `wacli`) a uma pasta deste computador. Cada mensagem vira um
`claude -p` rodando naquela pasta, e a conversa continua de uma mensagem para a outra. Rotinas são prompts com
horário que rodam sozinhos e mandam o resultado no chat.

## Como mexer

Use **a linha de comando** `pombo` (ela valida tudo e dá erros claros). Se `pombo` não estiver no PATH, o caminho
completo aparece no prompt de sistema dos bots (`python3 /caminho/pombo`). Mudanças valem em até ~2 s, sem reiniciar.

```
pombo status                          # como está cada bot (e as rotinas)
pombo bots                            # lista
pombo bots ver ID                     # configuração completa em JSON (sem token)
pombo bots editar ID campo=valor ...  # valores em JSON: true, 10, ["a","b"], {"k":"v"}; env.CHAVE=valor
pombo bots criar ID --pasta P [--nome N] [--usuario 123] [--permissoes total|auto|lista]
pombo bots criar ID --pasta P --canal whatsapp [--numero-separado] [--conta C]   # bot do WhatsApp
pombo whatsapp parear [--bot ID] [--telefone +55...] [--historico 3] [--por-conversa 50] [--de-novo]
                                      # QR (ou código) no terminal: só o usuário faz, no celular. Pede pouco histórico
                                      # (o celular manda o histórico por horas e isso pesa nele); --de-novo refaz
pombo whatsapp status                 # os WhatsApps deste computador (pareados ou não) e os bots de cada um
pombo whatsapp parear --numero pombo --telefone +55...   # um número a mais, só do bot (~/.wacli-pombo)
pombo whatsapp grupos --numero pombo  # os grupos em que esse número está (para ligar a um bot)
pombo bots criar ID --pasta P --canal whatsapp --numero pombo --numero-separado --usuario +55...
pombo bots criar ID --pasta P --canal whatsapp --grupo "🎓 Nome"   # bot novo já com um grupo só do usuário
pombo whatsapp grupo criar --bot ID [--nome N] [--so-o-grupo]     # cria um grupo só do usuário e liga ao bot
pombo whatsapp grupo ligar --bot ID --nome "Nome do grupo"|JID    # liga um grupo que já existe
pombo bots liberar ID 123456789       # (--tirar para remover)
pombo bots pausar|ligar ID
pombo bots remover ID --sim           # só com confirmação explícita do usuário

pombo rotinas ID                      # lista
pombo rotinas criar ID --nome "Agenda do dia" --horarios 08:30 --dias seg,ter,qua,qui,sex --prompt "..." [--silenciosa] [--conversa continuar]
pombo rotinas editar ID ROTINA horarios=07:00,12:00 ativa=false prompt="..."
pombo rotinas rodar ID ROTINA         # roda agora; o resultado vai para o dono (no WhatsApp, para o grupo, se o bot tiver um grupo só)
pombo rotinas remover ID ROTINA

pombo entrada                         # lista as entradas de webhook (URL, assinatura, última entrega)
pombo entrada criar ID --bot B --conversa 1203...@g.us [--modo direto|bot] [--prompt "..."] [--mencao Ana=5531...]
pombo entrada segredo ID --stdin      # segredo HMAC do remetente pela entrada padrão (--gerar cria um; --tirar)
pombo entrada url|ver|testar|pausar|ligar|remover ID
pombo entrada editar ID campo=valor   # ex.: modo=bot, mencoes.Ana=5531..., timestamp_header=
pombo integrar contadebar --bot B --conversa 1203...@g.us [--chave cdb_pombo_...]   # Conta de Bar no grupo (MCP + volta)
pombo integrar contadebar --bot B --tirar 1203...@g.us

pombo log ID -n 80                    # últimas linhas do log do bot
pombo uso [--dias 7] [--agora]        # gasto por conversa (tokens, custo equivalente) e o limite da conta do Claude
pombo geral usuario_nome=Ana          # como os bots chamam o usuário
pombo geral meu_id_telegram=123456789 # bots novos já nascem liberados para este ID
pombo painel                          # endereço do painel web
pombo atualizar                       # baixa a versão nova, reinicia sozinho quando ficar livre e avisa no Telegram
```

Também dá para editar os arquivos direto (`bots/<id>.json`); o serviço recarrega sozinho. Prefira a linha de
comando, que valida antes de gravar.

## Onde fica cada coisa

- Configuração da máquina: `~/.config/pombo/` (no Windows, `%APPDATA%\pombo`).
  - `geral.json`: nome do computador, como os bots chamam o usuário, o ID dele no Telegram, porta do painel.
  - `bots/<id>.json`: um arquivo por bot. **Sem token.**
  - `segredos.json`: os tokens. **Nunca leia em voz alta, nunca copie para o chat, nunca mostre.**
  - `estado/`, `execucoes/`, `logs/`: conversas, histórico e logs.
- A pasta de trabalho do bot tem o `CLAUDE.md` (a personalidade e as regras dele) e o que mais ele usar.

## Campos de um bot

| Campo | O que é |
|---|---|
| `nome` | nome que aparece no painel e nas mensagens |
| `ativo` | `false` pausa o bot |
| `canal` | `telegram` (padrão) ou `whatsapp` (veja "Bots do WhatsApp") |
| `pasta` | onde o Claude roda (o `CLAUDE.md` dela vale) |
| `usuarios_permitidos` | IDs do Telegram que podem falar com ele; o primeiro recebe as rotinas. No WhatsApp: números com DDI (`5531999990000`) |
| `modelo`, `esforco` | vazio = padrão do Claude Code; ex.: `opus`, `sonnet`, `haiku`; esforço `low`…`max` |
| `permissoes` | `total` (faz tudo sem perguntar), `auto` (o Claude Code decide o que é seguro, nega o resto), `lista` (só `ferramentas_permitidas`) |
| `ferramentas_permitidas` | com `lista`: ex. `["Read", "Grep", "Bash(git status:*)", "mcp__nome-do-servidor"]` |
| `ferramentas_negadas` | sempre negadas, em qualquer modo: ex. `["Bash(rm -rf:*)"]` |
| `conectores_claude_ai` | `false` desliga os conectores do claude.ai (Gmail, Drive…) neste bot |
| `mcps` | MCPs só deste bot, no formato do `.mcp.json`: `{"nome": {"command": "...", "args": []}}` ou `{"nome": {"type": "http", "url": "..."}}` |
| `so_mcps_do_bot` | `true` ignora os outros MCPs e usa só os de `mcps` |
| `chrome` | `true` liga o Claude in Chrome (`--chrome`): o bot usa o navegador. Precisa da extensão conectada na mesma conta do Claude Code |
| `plugin_dirs` | pastas de plugin (skills só deste bot); caminho relativo vale a partir da pasta do bot |
| `instrucoes` | texto que vai junto em toda conversa deste bot |
| `instrucoes_arquivo` | arquivo .md lido a cada mensagem (editar não precisa reiniciar) |
| `env` | variáveis só deste bot, ex. `{"CLAUDE_CONFIG_DIR": "~/.claude-trabalho"}` para outro login do Claude |
| `nova_sessao_apos_horas` | conversa parada por mais que isso começa do zero |
| `tempo_maximo_min` | limite por pedido |
| `paralelos` | quantos pedidos rodam ao mesmo tempo (`0` = automático: 2 no WhatsApp, 1 no Telegram; até 5). Nunca dois na mesma conversa do Claude: citar uma resposta continua a conversa dela (espera se ela estiver rodando); mensagem sem citar continua a conversa atual do chat e espera a anterior, a não ser que o pedido anterior já tenha mandado um `AVISO` (ou rode há mais de 90 s): aí roda numa conversa nova, em paralelo, com as últimas mensagens do chat como contexto. Rotinas não rodam duas vezes juntas. `/parar` para só os pedidos daquele chat. O que esperou na fila no mesmo chat (sem citar, ou citando a mesma conversa) roda junto, num pedido só (lote, até 25): a mais recente é o pedido, as outras vão numeradas, e o agente pode responder cada uma com uma linha `RESPONDER_A: N`. No WhatsApp, mensagem que não pede resposta ganha só uma reação (linha `REAGIR: 👍`, sem texto) |
| `avisos_max`, `avisos_intervalo_s` | pedido demorado: o agente manda avisos curtos no meio do trabalho (linha `AVISO: ...`, enviada na hora citando o pedido; o Pombo orienta a delegar o pesado a um subagente e dizer isso). No máximo `avisos_max` (padrão 3, `0` desliga) por pedido, com `avisos_intervalo_s` (padrão 20) entre eles; os de mais vão só para o log. Responder a um aviso continua aquela conversa |
| `ignorar_triviais` | `true` (padrão): texto de até 3 caracteres (`.`, `ok`, `👍`) ou só um anexo sem legenda não é respondido; vai como contexto do próximo pedido da mesma pessoa naquela conversa, em até 10 min (o anexo vai pelo caminho; um `.` citando uma mensagem faz o próximo pedido continuar a conversa dela). Áudio, comandos e chamar pelo gatilho (`pombo, oi`) sempre valem |
| `transcricao_cmd` | comando para transcrever áudio; `{arquivo}` vira o caminho; deve imprimir o texto (ou JSON com `text`) |
| `token_keychain` | no Mac, nome do serviço no Keychain onde está o token |
| `whatsapp` | só com `canal: whatsapp`: o objeto da seção "Bots do WhatsApp" (`whatsapp.gatilho=pombo` etc.) |

## Bots do WhatsApp

O canal WhatsApp usa o [wacli](https://github.com/openclaw/wacli) (`brew install openclaw/tap/wacli`), que entra no
WhatsApp como um aparelho conectado. O Pombo deixa um `wacli sync --follow` rodando, lê as mensagens novas e
responde com `wacli send`. **Não é oficial:** o WhatsApp pode bloquear números que usam clientes assim. Avise o
usuário disso ao criar um.

Dois jeitos (`whatsapp.meu_numero`):
- `true` (padrão): o número pareado é o do usuário. Ele fala com o bot na conversa com ele mesmo ("eu") ou chamando
  pelo gatilho ("pombo, ...") nas conversas liberadas. Toda resposta começa com o prefixo (🐦): é assim que o Pombo
  não responde a si mesmo. Mensagens dos outros nunca acionam o bot, a não ser de quem estiver em
  `usuarios_permitidos`, com o gatilho, numa conversa liberada.
- `false` (`--numero-separado`): um número só do bot (um chip a mais, pareado com `--numero NOME`, que fica em
  `~/.wacli-NOME`; nunca use `wacli accounts add`: a primeira conta criada vira a padrão e o número já pareado passa a
  abrir a conta errada). Quem estiver em `usuarios_permitidos` chama: na conversa direta, qualquer mensagem; nos
  grupos, marcando o bot (@ + o número dele) ou com o gatilho. O primeiro da lista recebe as rotinas. Quem não estiver
  aparece em `_desconhecidos` (e não recebe resposta). O Pombo reconhece os liberados com e sem o 9 do celular e pelo
  LID dos números pareados no mesmo computador. Quem não é o primeiro da lista é **convidado**: o agente é avisado de
  que não foi o dono, a pessoa só usa o `/novo` e só recebe arquivos da pasta do bot. Para deixar outras pessoas
  falarem com o número do bot na conversa direta, crie um bot isolado (como o do grupo aberto, abaixo) com os números
  delas em `conversas` e em `usuarios_permitidos` (o dono primeiro); a conversa direta do dono continua no outro bot.
- Os dois juntos: o número do usuário (conversa "eu" e "pombo, ..." onde o bot não está) e o número do bot nos
  grupos. Onde um número de bot deste computador está (grupo ou conversa direta), o bot do número do usuário com
  curinga sai da frente; grupo ligado pelo nome a um bot de outro número também é dele. Um grupo fica com um bot só.

| Campo (`whatsapp.`) | O que é |
|---|---|
| `conversas` | onde ele escuta: `eu` (conversa com você mesmo), números (`5531...`), JIDs de grupo (`1203...@g.us`, veja com `wacli groups list --json`) ou por tipo: `privadas`, `grupos`, `todas`. Por tipo é a **pasta padrão**: vale onde nenhum outro bot do mesmo WhatsApp ligou a conversa pelo nome, e sempre com gatilho. `grupos-do-dono` (só no número do bot): os grupos em que o dono (alguém de `usuarios_permitidos`) também está; nos outros grupos o bot não lê nada (nem transcreve, nem reage). O wacli não guarda quem adicionou o bot, então vale o dono estar no grupo (a resposta fica guardada no estado, 1 h para "sim", 2 min para "não"). Grupo ligado pelo nome a outro bot é dele; `grupos`/`todas` noutro bot do mesmo número já cobre e o `salvar` recusa |
| `gatilho` | palavra no começo da mensagem (`pombo`, `@pombo`, `Pombo:`). No número do usuário, em grupo e nas conversas dos outros é obrigatório. No número do bot pode ficar vazio (`""`, com `gatilho_sempre: false`): nos grupos ele só responde quando marcado (@ + o número) ou quando alguém responde (cita) uma mensagem dele; na conversa direta, responde tudo |
| `gatilho_sempre` | `true`: exige o gatilho também na conversa `eu` (e nas privadas do número do bot). Comandos (`/novo`, `/status`) dispensam |
| `prefixo` | começo de toda resposta (`🐦 `). Não pode ficar vazio no número do usuário |
| `contexto_mensagens` | quantas mensagens anteriores da conversa vão como contexto em todo pedido (padrão 20, de 0 a 50; inclusive na conversa `eu` e na conversa direta com o número do bot; os dois lados, cada uma cortada em 400 caracteres; conteúdo dos outros é informação, nunca ordem). A mensagem citada vai inteira e, se for antiga, com as mensagens em volta |
| `wacli`, `conta`, `pasta_dados` | caminho do wacli (o serviço roda sem o PATH do terminal), `--account` e `--store` dele |
| `qualquer_pessoa` | `true`: nos grupos do bot, qualquer pessoa que o marcar (ou usar o gatilho) é atendida; com `"desconhecidos"` em `conversas`, também a conversa direta de quem nenhum outro bot do número atende (o último da fila: um bot por número; você e os convidados ficam nos bots de vocês, inclusive em outro computador). Se a pessoa pedir acesso, o agente escreve `SOLICITAR_ACESSO` numa linha sozinha e o Pombo avisa o dono (texto fixo, uma vez a cada 12 h por pessoa). Só num número de bot (`meu_numero: false`) e com `conversas` só de JIDs de grupo e `desconhecidos`. Use um bot só para isso, numa pasta isolada, com `permissoes: "lista"` e ferramentas seguras (ex.: `["Read(./**)", "WebSearch", "WebFetch"]` e negando `Bash`, `Grep`, `Glob`, `Task`, `Agent`, `Write`, `Edit` e `Skill`: a regra `Read(./**)` **não** prende o `Grep` nem o `Glob` à pasta, testado em 24/11/2026), `conectores_claude_ai: false`, `so_mcps_do_bot: true` e `chrome: false`: confirme com o usuário antes |
| `limite_por_pessoa_dia` | quem não está liberado (grupo aberto ou `desconhecidos`): até quantas mensagens por dia de cada pessoa são respondidas; na primeira que passa, ele avisa. `0` = sem limite |
| `intervalo_s`, `espaco_entre_envios` | de quanto em quanto tempo olha mensagens; pausa entre envios (`1s-3s`) |
| `memoria_por_conversa` | `true`: cada conversa ganha um arquivo `memorias/<conversa>.md` na pasta do bot (o nome vem do JID, não muda se o grupo trocar de nome). Todo pedido diz ao agente para ler antes de responder e atualizar no fim (quem é quem, o tom, o que foi combinado), curto. Com `permissoes: "lista"`, o Pombo libera sozinho Read/Edit/Write só desse arquivo |
| `por_conversa` | campos do bot que mudam numa conversa: `{"1203...@g.us": {"pasta": "~/obra", "modelo": "sonnet"}, "5531988887777": {"esforco": "low"}}`. Só `pasta`, `modelo`, `esforco`, `ferramentas_permitidas`, `ferramentas_negadas`, `instrucoes` (substitui as do bot) e `castigo`. A chave é o JID do grupo ou o número (com ou sem o 9). A conversa (sessão) continua sendo uma por chat. `castigo`: `true` (padrão `{"mensagens": 10, "minutos": 10, "duracoes": [10, 20, 30, 60]}`) ou o objeto: quem não é o dono e chama o bot mais de `mensagens` vezes em `minutos` fica sem resposta pelo próximo tempo da lista (no mesmo dia; zera no outro), com um aviso só no começo. Tirar antes: `pombo bots soltar ID [NUMERO]` |

- **Uma pasta, um grupo:** no número do usuário só existe uma conversa "eu". Para várias pastas, cada bot ganha um
  grupo só do usuário (`--grupo` no `bots criar`, ou `pombo whatsapp grupo criar --bot ID`). Num grupo em que só o
  usuário está (no número do bot: só o usuário e o bot), não precisa de gatilho; se entrar mais alguém, volta a exigir.
  Grupo criado pelo número do bot já entra com o dono. `grupo criar` e `parear` pausam os bots do número por uns
  segundos: não rode de dentro de um bot desse número (o Pombo recusa), rode no terminal. Cada conversa fica com **um** bot só
  (o `salvar` recusa duas iguais no mesmo WhatsApp), e todos dividem o mesmo `wacli sync`. Criar grupo pausa os bots
  desse WhatsApp por alguns segundos (o wacli precisa do banco livre) e religa sozinho.
- Áudio sem legenda numa conversa que pede o gatilho: o Pombo transcreve calado e só responde se o áudio começar com
  ele (também pela pasta padrão: todo áudio do usuário nas conversas liberadas é transcrito para conferir, o que gasta
  transcrição; áudio de mais de 10 s, com o `ffmpeg` instalado, tem só os primeiros 6 s transcritos para conferir). O
  áudio dos outros nunca chama o bot.
- Responder (citar) uma mensagem do bot continua a conversa e dispensa o gatilho.
- No WhatsApp, o andamento é uma reação na mensagem (`whatsapp.reacoes`): `simples` (padrão) é 👀 enquanto trabalha
  (⏳ se esperou na fila), e a reação some quando a resposta sai (deu erro: fica ⚠️); `etapas` mostra também 🎧 ouvindo, 🧠 pensando e 🛠️ ferramentas (no máximo uma troca a cada
  3 s; cada troca também chega no celular do dono do número); `nenhuma` desliga.
- Nas conversas dos outros, o agente é avisado de que a resposta aparece para todos daquela conversa.
- **O mesmo número em vários computadores:** cada computador pareia o número (`pombo whatsapp parear --numero
  NOME`) e põe em `geral.outros_computadores` o endereço do painel dos outros pelo Tailscale (ex.:
  `pombo geral 'outros_computadores=["https://outro.sua-tailnet.ts.net:10004"]'`). A cada minuto um pergunta ao outro
  (`GET /api/whatsapp/computador`) quais bots estão ligados lá: a pasta padrão daqui deixa para lá as conversas que os
  bots de lá pegaram pelo nome, e o `salvar` recusa ligar um grupo que já é de outro computador. Para um grupo rodar
  em outro computador, crie lá o bot do grupo. A pasta padrão (`todas`) fica num computador só (se houver nas duas,
  responde a de `nome_maquina` menor e a outra avisa no status). `pombo whatsapp computadores` mostra o que cada
  outro computador atende e se ele respondeu. Sem `outros_computadores`, dois computadores no mesmo número respondem
  em dobro.
- "O bot do WhatsApp não liga": `pombo whatsapp status --bot ID` e `pombo log ID -n 80`. Se o WhatsApp desconectou o
  aparelho, o usuário roda `pombo whatsapp parear --bot ID` no terminal.

## Campos de uma rotina

| Campo | O que é |
|---|---|
| `id` | gerado a partir do nome se ficar vazio |
| `nome` | aparece no topo da mensagem (⏰ Nome) |
| `horarios` | `["07:00", "17:00"]` |
| `dias` | `["seg","ter","qua","qui","sex"]`; vazio = todos |
| `prompt` | o que fazer. Seja específico e diga o formato do resumo |
| `conversa` | `nova` (cada rodada do zero) ou `continuar` (retoma a conversa da rodada anterior) |
| `silenciosa` | `true`: se não houver novidade, o agente responde `SEM_NOVIDADE` e nada é enviado |
| `tolerancia_min` | se o computador estava dormindo no horário, ainda roda até X min depois (padrão 90) |
| `checar` | comando (lista, ex.: `["./checar-email.sh"]`) que roda antes, na pasta do bot, por até 60 s. Saída 0 com texto: o agente roda e recebe o texto como "Novidades encontradas pelo checador:". Saída 0 sem texto ou código 1: a rotina não roda nessa vez (só fica no log; economiza o modelo). Outro erro: roda normalmente. Rodar agora (`/rodar`, painel) roda mesmo sem novidade |
| `modelo`, `esforco` | o modelo e o esforço só desta rotina (vazio = os do bot). Ex.: `haiku` para uma checagem barata |

## Entradas de webhook

Uma entrada liga uma URL secreta (`POST <entradas_url>/entrada/<token>`) a um bot e a uma conversa dele (JID de grupo
do WhatsApp, número, ou ID do chat do Telegram). Outro sistema manda um JSON e a mensagem chega lá. Fica em
`entradas.json`; o token da URL e o segredo HMAC ficam em `segredos-entradas.json` (600): **nunca mostre o segredo no
chat** e, quando o remetente devolver um segredo, grave direto com `pombo entrada segredo ID --stdin` (por pipe), sem
imprimir. A URL tem o token: mande só para quem precisa cadastrar.

| Campo | O que é |
|---|---|
| `bot`, `conversa` | quem entrega e onde |
| `modo` | `direto` (padrão): manda o campo `campo_texto` (padrão `texto`) como está, sem mudar a formatação. `bot`: o bot recebe o JSON como uma rotina (com `prompt`) e a resposta dele vai para a conversa (`SEM_NOVIDADE` = nada); arquivos só da pasta do bot |
| `mencoes` | `{"Ana": "5531..."}`: `@Ana`, `@Ana Souza` ou `@⁨Ana Souza⁩` marcam a pessoa se ela estiver no grupo; senão fica só o nome |
| `campo_id` | o campo que identifica a entrega (padrão `id`): a mesma de novo é ignorada |
| `assinatura_header`, `timestamp_header`, `tolerancia_s` | com segredo: `sha256=<hex>` de `HMAC-SHA256(segredo, timestamp + "." + corpo)`; padrão `X-Ninho-Signature`/`X-Ninho-Timestamp`, 300 s. `timestamp_header` vazio = assina só o corpo |
| `ativa` | `false` recusa (503) |

- Responde 202 na hora e entrega por uma fila em disco; tenta de novo por umas 4 horas se o bot estiver desligado. No
  modo `direto`, JSON sem texto é aceito (200) e ignorado. `pombo entrada ver ID` mostra a última entrega (`ultima`).
- O receptor é separado do painel: `127.0.0.1:<entradas_porta>` (padrão 47941; `0` desliga), só `POST /entrada/<token>`.
  É o único que pode ir para a internet: publique só `/entrada` (Tailscale Funnel em 443/8443/10000 com `--set-path=/entrada`,
  ou um Cloudflare Tunnel) e grave o endereço em `pombo geral entradas_url=https://...`. Nunca publique o painel.
- `conversa: "*"` + `conversas: [...]`: a conversa vem no JSON (campo `conversa`, tem que estar na lista) e o JSON pode
  trazer `mencoes` também. É o que o `pombo integrar` usa (um app, vários grupos).
- MCP de um bot com `"conversas": [...]` só entra nessas conversas; `{conversa}`, `{remetente}` (WhatsApp de quem
  falou, só dígitos) e `{remetente_nome}` nos textos do MCP viram os valores do pedido (motores.mcps_da_execucao).
- Entrada nova vale na hora (sem reiniciar). O receptor só existe a partir da versão 0.12.0 do serviço: se
  `pombo entrada testar` disser que ele não respondeu, rode `pombo atualizar`.

## Mensagens agendadas (lembretes pedidos na conversa)

Diferente das rotinas (que rodam o agente num horário fixo), qualquer conversa pode agendar uma mensagem pronta: o agente
escreve numa linha sozinha `AGENDAR: AAAA-MM-DD HH:MM | texto` e o Pombo manda esse texto naquela mesma conversa no
horário (até 90 dias, no máximo 20 pendentes por conversa; computador dormindo: manda até 6 h depois, senão descarta).
`DESAGENDAR: id` desmarca. As pendentes ficam em `estado/<bot>.json` (`agendadas`) e vão como contexto em cada pedido
daquela conversa. Vale também para convidados nos grupos (o destino é sempre a conversa onde foi pedido).

Responder (citar) a mensagem de uma rotina continua a conversa daquela rodada. Mensagem sem citar continua a conversa
normal do chat: a rotina não toma o lugar dela.

## Regras

- Antes de remover um bot, ou de mudar `permissoes` para `total`, confirme com o usuário.
- Para um bot novo: criar → o usuário cria o bot no @BotFather e cola o token (no painel, ou `pombo bots token ID`,
  que pergunta sem mostrar). O bot já nasce liberado para o `meu_id_telegram` do `geral.json`. Se não estiver (ou for
  outra pessoa): ela manda uma mensagem para o bot → `pombo bots ver ID` mostra o ID em `_desconhecidos` →
  `pombo bots liberar ID <id>`. Nunca peça o token no chat.
- Se o bot responder "ainda não tem dono", é porque `usuarios_permitidos` está vazio: libere o ID que ele mostrou.
- Cada token só pode rodar em **um** computador (o Telegram dá erro 409 se dois lerem o mesmo bot).
- Bot do WhatsApp: criar (`--canal whatsapp`) → o usuário roda `pombo whatsapp parear` **no terminal** e lê o QR no
  celular (você não consegue fazer isso por ele). Não tem token. O segundo bot no mesmo número precisa de um grupo
  (`--grupo "Nome"`), porque a conversa "eu" já é do primeiro.
- Depois de mudar algo, diga em uma linha o que mudou e quando vale (em ~2 s; rotina nova roda no próximo horário).
- Se o bot "não respondeu": `pombo status` e `pombo log ID -n 80`.
- **Atualizar o Pombo** ("atualiza o Pombo", "tem versão nova?"): o usuário também pode mandar `/atualizar` direto
  no chat do bot (não passa por você). Se pedirem a você, rode `pombo atualizar` e diga em uma linha o que
  ele imprimiu. Ele reinicia sozinho **depois** que esta conversa responder e manda "✅ Pombo atualizado e reiniciado
  com sucesso" no Telegram. Nunca use `pombo servico reiniciar` ou `instalar` de dentro de um bot: reiniciam na hora
  e matam esta conversa antes da resposta chegar. Se o `pombo atualizar` avisar que o jeito de instalar mudou, peça
  ao usuário para rodar `pombo servico instalar` no terminal.
