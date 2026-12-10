"""Quanto cada conversa gasta e quanto da conta do Claude já foi usado. Não gasta token nenhum.

- Cada pedido ou rotina vira uma linha em uso/AAAA-MM.jsonl: bot, conversa, tokens (somados das mensagens do agente e
  dos subagentes) e o custo equivalente na API. O `total_cost_usd` do Claude Code é o acumulado da sessão (com
  --resume ele continua somando), então aqui fica a diferença para a execução anterior da mesma sessão.
- De 30 em 30 min (`FOTO_S`), uma foto do uso da conta em uso/conta.jsonl: o limite da semana e o de 5 h (em %) e os
  créditos extras (ligados? quanto já foi). Vem do mesmo endereço que o Claude Code usa para mostrar o uso
  (api/oauth/usage), com o login do Claude Code deste computador; sem login por arquivo (Keychain no Mac, chave de
  API), não tem foto, e o resto funciona igual.
- Os arquivos nunca são cortados (ao contrário de execucoes/, que guarda só os últimos pedidos).
"""
import datetime as dt
import json
import os
import threading
import time
import urllib.request

from . import config

FOTO_S = 30 * 60
ENDERECO = "https://api.anthropic.com/api/oauth/usage"
_trava = threading.Lock()
_ultima_foto = [0.0]
TOKENS = (("entrada", "input_tokens"), ("saida", "output_tokens"), ("cache_lida", "cache_read_input_tokens"),
          ("cache_criada", "cache_creation_input_tokens"))


def contar_tokens(evento, contagem, vistos):
    """Soma o `usage` de uma mensagem do agente (ou de um subagente) em `contagem`. A mesma mensagem chega em vários
    eventos (um por bloco de conteúdo), todos com o mesmo uso: conta uma vez só, pelo id."""
    m = evento.get("message") or {}
    u = m.get("usage")
    if evento.get("type") != "assistant" or not isinstance(u, dict):
        return
    mid = m.get("id")
    if mid:
        if mid in vistos:
            return
        vistos.add(mid)
    for nome, campo in TOKENS:
        contagem[nome] = contagem.get(nome, 0) + int(u.get(campo) or 0)


def _arq(nome):
    return config.caminho("uso", nome)


def _anexar(nome, dados):
    arq = _arq(nome)
    with _trava:
        try:
            os.makedirs(os.path.dirname(arq), exist_ok=True)
            with open(arq, "a", encoding="utf-8") as f:
                f.write(json.dumps(dados, ensure_ascii=False) + "\n")
        except OSError:
            pass


def registrar(bot_id, conversa, nome, tipo, rotina, sessao, info, inicio=None):
    """Uma execução (pedido, rotina ou entrada). `info`: o que rodar_agente devolveu (custo_usd, tokens)."""
    total = info.get("custo_usd")
    custo = None
    if total is not None:
        arq = _arq("_sessoes.json")
        with _trava:
            ultimo = config.ler_json(arq, {})
            antes = ultimo.get(sessao or "", 0.0) if sessao else 0.0
            custo = total - antes if total >= antes else total
            if sessao:
                ultimo.pop(sessao, None)
                ultimo[sessao] = total
                for k in list(ultimo)[:-2000]:
                    ultimo.pop(k)
                config.gravar_json(arq, ultimo)
    quando = dt.datetime.fromtimestamp(inicio or time.time())
    _anexar(f"{quando:%Y-%m}.jsonl", {
        "quando": f"{quando:%Y-%m-%d %H:%M:%S}", "bot": bot_id, "conversa": str(conversa or ""),
        "nome": nome or "", "tipo": tipo, "rotina": rotina, "sessao": sessao,
        "custo_usd": round(custo, 6) if custo is not None else None, "tokens": info.get("tokens") or {}})


# ---------------------------------------------------------------- a conta do Claude

def _token_do_claude():
    pasta = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    d = config.ler_json(os.path.join(pasta, ".credentials.json"), {})
    o = d.get("claudeAiOauth") or {}
    if not o.get("accessToken"):
        return ""
    if o.get("expiresAt") and o["expiresAt"] / 1000 < time.time():
        return ""  # vencido: o próprio Claude Code renova no próximo pedido
    return o["accessToken"]


def foto_da_conta(timeout=15):
    """Lê o uso da conta agora e guarda em uso/conta.jsonl. Devolve a foto, ou None (sem login, erro, limite)."""
    token = _token_do_claude()
    if not token:
        return None
    req = urllib.request.Request(ENDERECO, headers={"Authorization": "Bearer " + token,
                                                    "anthropic-beta": "oauth-2025-04-20"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.loads(r.read().decode("utf-8"))
    except Exception:  # noqa: BLE001 (sem rede, 401, 429: fica para a próxima)
        return None
    semana, cinco, extra = d.get("seven_day") or {}, d.get("five_hour") or {}, d.get("extra_usage") or {}
    foto = {"quando": f"{dt.datetime.now():%Y-%m-%d %H:%M:%S}",
            "semana_pct": semana.get("utilization_precise", semana.get("utilization")),
            "semana_renova": semana.get("resets_at"),
            "cinco_horas_pct": cinco.get("utilization_precise", cinco.get("utilization")),
            "extra_ligado": bool(extra.get("is_enabled")), "extra_usado": extra.get("used_credits"),
            "extra_moeda": extra.get("currency")}
    _anexar("conta.jsonl", foto)
    return foto


def talvez_foto(agora=None):
    """Chamado pelo agendador (a cada ~20 s): tira a foto da conta de FOTO_S em FOTO_S, numa thread."""
    agora = agora or time.time()
    if agora - _ultima_foto[0] < FOTO_S:
        return
    _ultima_foto[0] = agora
    threading.Thread(target=foto_da_conta, name="uso-da-conta", daemon=True).start()


# ---------------------------------------------------------------- relatório

def _ler_jsonl(arq):
    saida = []
    try:
        with open(arq, encoding="utf-8") as f:
            for linha in f:
                try:
                    saida.append(json.loads(linha))
                except ValueError:
                    pass
    except OSError:
        pass
    return saida


def execucoes(desde):
    """As execuções desde `desde` (datetime)."""
    pasta = config.caminho("uso")
    try:
        nomes = sorted(n for n in os.listdir(pasta) if n[:2] == "20" and n.endswith(".jsonl"))
    except OSError:
        return []
    ini = f"{desde:%Y-%m-%d %H:%M:%S}"
    return [x for n in nomes if n[:7] >= f"{desde:%Y-%m}" for x in _ler_jsonl(os.path.join(pasta, n))
            if x.get("quando", "") >= ini]


def fotos(desde):
    ini = f"{desde:%Y-%m-%d %H:%M:%S}"
    return [x for x in _ler_jsonl(_arq("conta.jsonl")) if x.get("quando", "") >= ini]


def subida_da_semana(fs):
    """Quanto o limite da semana subiu nessas fotos (somando só as subidas: quando a semana renova, o % cai)."""
    total, antes = 0.0, None
    for f in fs:
        p = f.get("semana_pct")
        if p is None:
            continue
        if antes is not None and p > antes:
            total += p - antes
        antes = p
    return total


def resumo(dias=7):
    """{conversas: [...], total_usd, tokens, semana: {agora, pico, subiu}, extra: {...}} dos últimos `dias`."""
    desde = dt.datetime.now() - dt.timedelta(days=dias)
    porconv = {}
    for x in execucoes(desde):
        chave = f"{x.get('bot')} · rotina {x.get('rotina')}" if x.get("tipo") == "rotina" else \
            (x.get("nome") or x.get("conversa") or x.get("bot"))
        c = porconv.setdefault(chave, {"conversa": chave, "bots": set(), "execucoes": 0, "custo_usd": 0.0,
                                       "tokens": {}, "rotina": x.get("tipo") == "rotina"})
        c["bots"].add(x.get("bot"))
        c["execucoes"] += 1
        c["custo_usd"] += x.get("custo_usd") or 0
        for k, v in (x.get("tokens") or {}).items():
            c["tokens"][k] = c["tokens"].get(k, 0) + (v or 0)
    total = sum(c["custo_usd"] for c in porconv.values())
    fs = fotos(desde)
    subiu = subida_da_semana(fs)
    for c in porconv.values():
        c["bots"] = sorted(b for b in c["bots"] if b)
        c["parte"] = c["custo_usd"] / total if total else 0.0
        # quanto da semana esta conversa usou, no máximo: a subida do limite no período vezes a parte dela no gasto
        # do Pombo (se outra coisa também usou a conta, como o Claude Code no terminal, a parte real é menor)
        c["semana_pct_max"] = subiu * c["parte"]
    ult = fs[-1] if fs else {}
    return {"dias": dias, "total_usd": total, "conversas": sorted(porconv.values(), key=lambda c: -c["custo_usd"]),
            "semana": {"agora": ult.get("semana_pct"), "renova": ult.get("semana_renova"), "subiu": subiu,
                       "pico": max((f.get("semana_pct") or 0 for f in fs), default=None),
                       "fotos": len(fs)},
            "extra": {"ligado": any(f.get("extra_ligado") for f in fs),
                      "usado": max((f.get("extra_usado") or 0 for f in fs), default=0),
                      "moeda": ult.get("extra_moeda")}}


def _mi(n):
    return f"{n / 1e6:.1f} mi" if n >= 100_000 else f"{n / 1e3:.0f} mil"


def texto(r, limite=15):
    """O resumo em texto curto (para o terminal ou para mandar no chat)."""
    linhas = [f"Uso dos últimos {r['dias']} dias: US$ {r['total_usd']:.2f} (equivalente na API)"]
    s = r["semana"]
    if s["fotos"]:
        linhas.append(f"Limite da semana: {s['agora']:.0f}% agora (pico {s['pico']:.0f}%); subiu {s['subiu']:.0f} "
                      f"pontos no período")
        e = r["extra"]
        linhas.append(f"Créditos extras: {'usados: ' + str(e['usado']) + ' ' + (e['moeda'] or '') if e['usado'] else 'nada usado'}"
                      f" ({'ligados' if e['ligado'] else 'desligados'})")
    else:
        linhas.append("Limite da semana: ainda sem foto da conta (sai de 30 em 30 min)")
    for c in r["conversas"][:limite]:
        t = c["tokens"]
        tok = sum(t.values())
        extra = f", ≤{c['semana_pct_max']:.1f}% da semana" if s["fotos"] else ""
        linhas.append(f"- {c['conversa']}: US$ {c['custo_usd']:.2f} ({c['parte'] * 100:.0f}%{extra}), "
                      f"{c['execucoes']} execuções" + (f", {_mi(tok)} tokens" if tok else ""))
    if len(r["conversas"]) > limite:
        linhas.append(f"(e mais {len(r['conversas']) - limite})")
    return "\n".join(linhas)
