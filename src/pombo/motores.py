"""Como chamar o agente. Hoje só o Claude Code (`claude -p`); outro motor entra aqui com o mesmo formato."""
import hashlib
import json
import os
import shutil
import threading
import time
import urllib.parse

from . import config

_trava_mcp = threading.Lock()  # dois pedidos do mesmo bot podem começar juntos


TROCAS = ("conversa", "remetente", "remetente_nome", "membros")


def _trocar(v, ctx):
    if isinstance(v, str):
        for k in TROCAS:
            if "{" + k + "}" in v:
                valor = ctx.get(k)
                if callable(valor):  # caro de calcular (quem está no grupo): só quando algum MCP usa
                    valor = valor()
                valor = str(valor or "")
                v = v.replace("{" + k + "}", urllib.parse.quote(valor) if k in ("remetente_nome", "membros") else valor)
        return v
    if isinstance(v, dict):
        return {k: _trocar(x, ctx) for k, x in v.items()}
    if isinstance(v, list):
        return [_trocar(x, ctx) for x in v]
    return v


def mcps_da_execucao(mcps, contexto=None):
    """Os MCPs do bot para este pedido. Um MCP com "conversas" só entra nessas conversas (sem contexto, como no
    painel, entra). Nos textos (url, headers, args, env), {conversa}, {remetente} (o WhatsApp de quem falou, só dígitos)
    e {remetente_nome} viram os valores deste pedido: assim o servidor sabe o grupo e quem falou sem o modelo dizer.
    {membros}: quem está no grupo, "Nome=5531...;Outro=5531..." (sem o próprio bot)."""
    ctx = contexto or {}
    conv = str(ctx.get("conversa") or "")
    out = {}
    for nome, srv in (mcps or {}).items():
        lista = [str(x) for x in (srv.get("conversas") or [])]
        if lista and contexto is not None and conv not in lista:
            continue
        out[nome] = _trocar({k: v for k, v in srv.items() if k != "conversas"}, ctx)
    return out


def _arquivo_mcp(bot_id, mcps):
    """O arquivo com os MCPs deste pedido. Igual para todos os pedidos (o caso comum): <bot>.json. Com valores da
    conversa: um arquivo por conteúdo (<bot>-<hash>.json), apagado depois de 2 dias sem uso."""
    texto = json.dumps({"mcpServers": mcps}, ensure_ascii=False, sort_keys=True)
    h = hashlib.sha1(texto.encode()).hexdigest()[:12]
    arq = config.caminho("mcp", f"{bot_id}-{h}.json")
    pasta = os.path.dirname(arq)
    with _trava_mcp:
        config.gravar_json(arq, {"mcpServers": mcps}, privado=True)
        try:
            for f in os.listdir(pasta):
                c = os.path.join(pasta, f)
                if f.startswith(bot_id + "-") and c != arq and time.time() - os.path.getmtime(c) > 2 * 86400:
                    os.remove(c)
        except OSError:
            pass
    return arq


def comando_claude(cfg, geral, bot_id, sistema, sessao, permitir=(), contexto=None):
    """Monta o comando e as variáveis de ambiente para um `claude -p` deste bot. O prompt vai pelo stdin.
    permitir: regras que o Pombo libera sempre no modo "lista" (ex.: o arquivo de memória da conversa).
    contexto: {"conversa", "remetente", "remetente_nome"} deste pedido (veja mcps_da_execucao)."""
    claude = shutil.which(geral.get("claude") or "claude") or geral.get("claude") or "claude"
    cmd = [claude, "-p", "--output-format", "stream-json", "--verbose", "--append-system-prompt", sistema]
    if sessao:
        cmd += ["--resume", sessao]
    perm = cfg["permissoes"]
    if perm == "total":
        cmd += ["--dangerously-skip-permissions"]
    elif perm == "auto":
        cmd += ["--permission-mode", "auto"]
    elif perm == "lista":
        cmd += ["--permission-mode", "dontAsk"]
        permitidas = list(cfg["ferramentas_permitidas"])
        if permitidas:
            # as fotos e os arquivos que chegam ficam fora da pasta do bot: sem isto, "abra com a ferramenta Read"
            # esbarra na lista (// = caminho absoluto, na regra do Claude Code)
            permitidas.append("Read(/" + os.path.realpath(config.caminho("anexos", bot_id)) + "/**)")
        permitidas += [p for p in permitir if p not in permitidas]
        if permitidas:
            cmd += ["--allowedTools", *permitidas]
    if cfg["ferramentas_negadas"]:
        cmd += ["--disallowedTools", *cfg["ferramentas_negadas"]]
    if cfg.get("modelo"):
        cmd += ["--model", cfg["modelo"]]
    if cfg.get("esforco"):
        cmd += ["--effort", cfg["esforco"]]
    if cfg.get("chrome"):  # Claude in Chrome: precisa da extensão instalada e conectada no navegador
        cmd += ["--chrome"]
    for p in cfg.get("plugin_dirs") or []:
        p = config.resolver(cfg, p)
        if os.path.isdir(p):
            cmd += ["--plugin-dir", p]
    if cfg["mcps"] or cfg["so_mcps_do_bot"]:
        mcps = mcps_da_execucao(cfg["mcps"], contexto)
        if mcps == cfg["mcps"]:
            arq = config.caminho("mcp", bot_id + ".json")
            with _trava_mcp:
                config.gravar_json(arq, {"mcpServers": mcps}, privado=True)
        else:
            arq = _arquivo_mcp(bot_id, mcps)
        cmd += ["--mcp-config", arq]
        if cfg["so_mcps_do_bot"]:
            cmd += ["--strict-mcp-config"]
    env = dict(os.environ)
    env.pop("CLAUDECODE", None)  # o bot pode ter sido iniciado de dentro de uma sessão do Claude Code
    env["POMBO_BOT"] = bot_id  # `pombo atualizar` usa para avisar no chat deste bot
    if not cfg["conectores_claude_ai"]:
        env["ENABLE_CLAUDEAI_MCP_SERVERS"] = "false"
    for k, v in (cfg.get("env") or {}).items():
        env[k] = os.path.expanduser(v)
    return cmd, env


def ler_evento(linha):
    """Uma linha do stream-json -> dict, ou None."""
    try:
        d = json.loads(linha)
    except ValueError:
        return None
    return d if isinstance(d, dict) else None
