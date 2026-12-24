"""Tokens réellement consommés, lus dans les journaux que Claude Code garde sur l'ordinateur.

Seuls les compteurs, le modèle et l'heure sont lus. Aucun texte de conversation n'est copié ni envoyé.
"""
import json, os, re
from datetime import datetime
from pathlib import Path

PRICING = json.loads((Path(__file__).resolve().parent.parent / "pricing.json").read_text(encoding="utf-8"))
KEYS = ("input", "write_5m", "write_1h", "read", "output")


def journals(session):
    """Journal de la session et de ses agents. Sans identifiant de session : tous ceux du dossier."""
    base = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    if session:
        return [*base.glob(f"*/{session}.jsonl"), *base.glob(f"*/{session}/subagents/**/*.jsonl")]
    folder = base / re.sub(r"[^A-Za-z0-9]", "-", str(Path.cwd()))
    return list(folder.glob("**/*.jsonl"))


def entries(path):
    with path.open(encoding="utf-8", errors="replace") as f:
        for raw in f:
            try:
                e = json.loads(raw)
                e["_t"] = datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")).timestamp()
            except (ValueError, KeyError, AttributeError, TypeError):
                continue
            yield e


def is_prompt(e):
    """Message écrit par la personne, et non un résultat d'outil."""
    if e.get("type") != "user" or e.get("isMeta") or e.get("isSidechain"):
        return False
    c = (e.get("message") or {}).get("content")
    return isinstance(c, str) or isinstance(c, list) and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c)


def agent_name(path):
    meta = path.with_suffix(".meta.json")
    try:
        return json.loads(meta.read_text(encoding="utf-8")).get("agentType") or "agent"
    except (OSError, ValueError):
        return "agent"


def price(model, u):
    model = re.sub(r"-\d{8}$", "", model.split("[")[0])
    rates = PRICING["models"].get(model)
    if u["input"] + u["write_5m"] + u["write_1h"] + u["read"] > 100_000:
        rates = PRICING["over_100k"].get(model, rates)
    return sum(u[k] * p for k, p in zip(KEYS, rates)) / 1e6 if rates else None


def measure(m, missions):
    """Compte la mission, du message qui l'a demandée à la réponse finale. None si aucun journal n'est lisible."""
    files = journals(m.get("session", ""))
    data = {f: list(entries(f)) for f in files}
    start, end = m["start"], m.get("end") or float("inf")
    before = max([x["end"] for x in missions if x.get("end") and x["id"] < m["id"]], default=0)
    if m.get("session"):
        prompts = [e["_t"] for f, es in data.items() if "subagents" not in f.parts for e in es if is_prompt(e)]
        # Fin : jusqu'au message suivant de la personne, sauf si une autre mission a commencé avant.
        following = min([t for t in prompts if t > end], default=float("inf"))
        if not any(end <= x["start"] < following for x in missions if x["id"] > m["id"]):
            end = following
        asked = [t for t in prompts if t <= start]
        start = max([before, *asked]) if asked else start
    calls = {}
    for f, es in data.items():
        who = agent_name(f) if "subagents" in f.parts else "ceo"
        for e in es:
            msg = e.get("message") or {}
            u = msg.get("usage")
            if e.get("type") != "assistant" or not u or not start <= e["_t"] <= end or msg.get("model") == "<synthetic>":
                continue
            split = u.get("cache_creation") or {}
            written = u.get("cache_creation_input_tokens") or 0
            hour = split.get("ephemeral_1h_input_tokens") or 0
            v = {"input": u.get("input_tokens") or 0, "write_5m": max(0, written - hour), "write_1h": hour,
                 "read": u.get("cache_read_input_tokens") or 0, "output": u.get("output_tokens") or 0}
            # Un même appel occupe plusieurs lignes du journal : on ne le compte qu'une fois.
            key = msg.get("id") or e.get("uuid")
            old = calls.get(key)
            calls[key] = (who, msg.get("model", ""), {k: max(v[k], old[2][k]) for k in KEYS} if old else v)
    if not calls:
        return None
    out = {"calls": len(calls), "usd": 0.0, "unpriced": [], "by": {}, **{k: 0 for k in KEYS}}
    for who, model, v in calls.values():
        for k in KEYS:
            out[k] += v[k]
        out["by"][who] = out["by"].get(who, 0) + v["input"] + v["write_5m"] + v["write_1h"] + v["output"]
        cost = price(model, v)
        if cost is None:
            if model not in out["unpriced"]:
                out["unpriced"].append(model)
        else:
            out["usd"] = round(out["usd"] + cost, 6)
    return out


def summary(u):
    """fresh : tokens nouveaux. read : contexte relu depuis le cache, beaucoup moins cher."""
    if not u:
        return None
    return {"fresh": u["input"] + u["write_5m"] + u["write_1h"] + u["output"], "read": u["read"],
            "usd": None if u["unpriced"] else u["usd"], "by": u["by"]}


def line(m):
    u = summary(m.get("usage"))
    head = f"Mission {m['id']} « {m['title']} »{'' if m.get('end') else ' (en cours)'} : "
    if not u:
        return head + "consommation non mesurée (journal de Claude Code introuvable)."
    n = lambda x: f"{x:,}".replace(",", " ")
    usd = "prix inconnu pour ce modèle" if u["usd"] is None else f"environ {u['usd']:.2f} $ au tarif API"
    by = ", ".join(f"{k} {n(v)}" for k, v in sorted(u["by"].items(), key=lambda x: -x[1]))
    return f"{head}{n(u['fresh'])} tokens nouveaux + {n(u['read'])} relus du cache, {usd}. Détail : {by}."


def note():
    return (f"Tokens : mesurés dans les journaux de Claude Code. Dollars : estimation au tarif API public "
            f"du {PRICING['checked']} ; avec un abonnement, la mission compte dans tes limites d'usage.")
