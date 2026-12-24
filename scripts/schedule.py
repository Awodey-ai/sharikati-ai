"""Missions récurrentes : Planificateur de tâches sous Windows, crontab sous macOS et Linux."""
import base64, hashlib, json, os, re, shlex, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

DAYS = {"mon": ("Monday", 1), "tue": ("Tuesday", 2), "wed": ("Wednesday", 3), "thu": ("Thursday", 4),
        "fri": ("Friday", 5), "sat": ("Saturday", 6), "sun": ("Sunday", 0)}
OFFICE = Path(__file__).resolve().parent / "office.py"
BUDGET = "2"  # plafond en dollars (tarif API) pour une exécution


def load(co):
    f = co / "schedule.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def public(co):
    """Ce que le bureau affiche, sans les chemins de l'ordinateur."""
    return {n: {k: v[k] for k in ("at", "days", "do")} for n, v in load(co).items()}


def store(co, items):
    (co / "schedule.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")


def tag(name):
    """Nom unique par projet, pour ne jamais toucher aux tâches d'un autre dossier."""
    return f"sharikati-{hashlib.sha256(str(Path.cwd()).encode()).hexdigest()[:8]}-{name}"


def windows_script(name, item):
    q = lambda v: "'" + str(v).replace("'", "''") + "'"
    days = item["days"]
    when = "-Daily" if days == "daily" else "-Weekly -DaysOfWeek " + ",".join(DAYS[d][0] for d in days.split(","))
    argument = f'"{OFFICE}" run {name}'
    return "\n".join([
        "$ErrorActionPreference = 'Stop'",
        f"$a = New-ScheduledTaskAction -Execute {q(sys.executable)} -Argument {q(argument)} -WorkingDirectory {q(Path.cwd())}",
        f"$t = New-ScheduledTaskTrigger {when} -At {q(item['at'])}",
        "$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 1)",
        f"Register-ScheduledTask -TaskName {q(tag(name))} -Action $a -Trigger $t -Settings $s -Force | Out-Null",
    ])


def powershell(script):
    code = base64.b64encode(("$ProgressPreference = 'SilentlyContinue'\n" + script).encode("utf-16-le")).decode()
    p = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", code], capture_output=True, text=True, errors="replace")
    if p.returncode:
        sys.exit(f"Planificateur Windows : {p.stderr.strip()[:500]}")


def cron_line(name, item):
    hour, minute = item["at"].split(":")
    days = "*" if item["days"] == "daily" else ",".join(str(DAYS[d][1]) for d in item["days"].split(","))
    run = f"cd {shlex.quote(str(Path.cwd()))} && {shlex.quote(sys.executable)} {shlex.quote(str(OFFICE))} run {name}"
    return f"{int(minute)} {int(hour)} * * {days} " + run.replace("%", r"\%") + f" # {tag(name)}"


def crontab(name, line=None):
    if not shutil.which("crontab"):
        sys.exit("crontab est absent de cet ordinateur : aucune mission programmée.")
    p = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    if p.returncode and "no crontab" not in p.stderr.lower():
        sys.exit(f"crontab illisible, rien n'est changé : {p.stderr.strip()}")
    lines = [x for x in (p.stdout.splitlines() if not p.returncode else []) if not x.endswith(f"# {tag(name)}")]
    p = subprocess.run(["crontab", "-"], input="\n".join(lines + ([line] if line else [])) + "\n", capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"crontab : {p.stderr.strip()}")


def add(co, name, opts, dry):
    item = {"at": opts.get("at", ""), "days": opts.get("days", "daily"), "do": " ".join(opts.get("do", "").split())}
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,29}", name):
        sys.exit("Nom invalide : lettres minuscules, chiffres et tirets.")
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", item["at"]):
        sys.exit("Heure invalide : --at 08:00")
    if item["days"] != "daily" and not set(item["days"].split(",")) <= set(DAYS):
        sys.exit(f"Jours : daily, ou une liste parmi {','.join(DAYS)}")
    if not item["do"]:
        sys.exit("Il manque la mission : --do \"brief\" ou --do \"<mission>\"")
    windows = os.name == "nt"
    if dry:
        return print(windows_script(name, item) if windows else cron_line(name, item))
    claude = shutil.which("claude")
    if not claude:
        sys.exit("La commande « claude » est introuvable. Installe Claude Code pour le terminal (https://code.claude.com/docs), puis recommence.")
    item.update(claude=claude, path=os.environ.get("PATH", ""))
    if windows:
        powershell(windows_script(name, item))
    else:
        crontab(name, cron_line(name, item))
    items = load(co)
    items[name] = item
    store(co, items)
    print(f"Programmé : {name}, {item['days']} à {item['at']}. L'ordinateur doit être allumé et ta session ouverte.")


def remove(co, name):
    items = load(co)
    if name not in items:
        sys.exit(f"Aucune mission programmée de ce nom. Liste : {', '.join(items) or 'vide'}")
    if os.name == "nt":
        powershell(f"$ErrorActionPreference = 'Stop'\nif (Get-ScheduledTask -TaskName '{tag(name)}' -ErrorAction SilentlyContinue) "
                   f"{{ Unregister-ScheduledTask -TaskName '{tag(name)}' -Confirm:$false }}")
    else:
        crontab(name)
    del items[name]
    store(co, items)
    print(f"Arrêté : {name}")


def command(co, args, options):
    dry = "--dry-run" in args
    text, opts = options([a for a in args if a != "--dry-run"], "at", "days", "do")
    action, _, name = text.partition(" ")
    if action == "add":
        return add(co, name, opts, dry)
    if action == "remove":
        return remove(co, name)
    for n, v in load(co).items():
        print(f"{n:<20} {v['days']:<16} {v['at']}  {v['do']}  (dernier passage : {v.get('last', 'jamais')})")


def permissions():
    """Droits d'une mission sans surveillance : lire, chercher, écrire les livrables et le résumé, tenir le registre.

    Le reste de company/ est exclu : schedule.json contient le programme que le planificateur lance."""
    allow = ["Read", "Glob", "Grep", "WebSearch", "WebFetch", "Agent", "Edit(company/outputs/**)", "Edit(company/brief.md)"]
    for shell in ("Bash", "PowerShell"):
        for python in ("python3", "python", "py"):
            for path in {str(OFFICE), OFFICE.as_posix()}:
                allow += [f'{shell}({python} "{path}" *)', f"{shell}({python} {path} *)"]
    return {"permissions": {"allow": allow, "deny": ["mcp__*"]}}


def run(co, name):
    """Appelé par le planificateur du système."""
    items = load(co)
    if name not in items:
        sys.exit(f"Mission programmée inconnue : {name}")
    item, logs = items[name], co / "logs"
    logs.mkdir(exist_ok=True)
    settings = (logs / "permissions.json").resolve()
    settings.write_text(json.dumps(permissions(), ensure_ascii=False), encoding="utf-8")
    env = {**os.environ, "PATH": item["path"], "SHARIKATI_SCHEDULED": "1"}
    with (logs / f"{datetime.now():%Y%m%d-%H%M}-{name}.log").open("w", encoding="utf-8") as out:
        code = subprocess.run([item["claude"], "-p", f"/{OFFICE.parent.parent.name} scheduled {name}", "--settings", str(settings),
                               "--permission-mode", "dontAsk", "--max-budget-usd", BUDGET],
                              stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, env=env).returncode
    items = load(co)
    if name in items:
        items[name]["last"] = f"{datetime.now():%Y-%m-%d %H:%M} {'ok' if code == 0 else 'échec, voir company/logs'}"
        store(co, items)
    sys.exit(code)
