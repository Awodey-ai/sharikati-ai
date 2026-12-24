# Missions récurrentes

## `schedule` : la personne veut programmer
1. Fixe avec elle : la mission, l'heure, les jours. Propose `brief` d'abord : il ne lance aucun agent. Une vraie mission consomme des tokens à chaque passage, donc conseille une fois par semaine et montre le coût de missions semblables avec `office.py costs`.
2. Montre ce que tu vas programmer et attends son accord : la commande ajoute une tâche à son ordinateur (Planificateur de tâches sous Windows, crontab sous macOS et Linux).
3. `office.py schedule add <nom> --at 08:00 --days daily --do "brief"`. Jours possibles : `daily` ou une liste comme `mon,thu`. `--dry-run` montre la tâche sans l'installer.
4. Voir : `office.py schedule list`. Arrêter : `office.py schedule remove <nom>`.

Dis-lui que l'ordinateur doit être allumé et sa session ouverte. Sous Windows, un passage manqué est rattrapé ensuite ; avec crontab, non. Le journal de chaque passage est dans `company/logs/`.

## `scheduled <nom>` : passage automatique, la personne est absente
1. Lis la mission `do` de `<nom>` dans `company/schedule.json`. `brief` : fais le **Résumé du matin**. Sinon : fais une **Mission** avec 2 employés au plus.
2. Écris seulement dans `company/outputs/` et `company/brief.md` : le reste est bloqué. Aucun connecteur, aucun envoi, aucune publication, aucun recrutement.
3. Une question pour la personne ? Écris-la dans `company/brief.md`, partie « à valider », et termine.
