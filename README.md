# Awodey Company

**شركة ديالك فيها 15 موظف كلهم AI، وسط Claude Code.**

Une entreprise de 15 employés IA dans Claude Code. Tu parles seulement au directeur général. Il choisit les bons employés, leur donne le travail, contrôle le résultat et te le rend.

## Installation

Il faut [Claude Code](https://code.claude.com/docs), Git et Python 3.8 ou plus récent.

**Le plus simple :** colle cette phrase dans Claude Code, il s'occupe de tout.

```
Installe ce skill dans le dossier .claude/skills/awodey-company de mon dossier utilisateur : https://github.com/Awodey-ai/awodey-company
```

**Ou dans un terminal** (macOS, Linux, PowerShell) :

```bash
git clone https://github.com/Awodey-ai/awodey-company "$HOME/.claude/skills/awodey-company"
```

Ensuite, **ouvre une nouvelle session** Claude Code dans le dossier de ton projet. Dans l'app Claude : onglet Code, session locale. Tape :

```
/awodey-company setup
```

Si Claude répond « Unknown skill », la session était déjà ouverte avant l'installation : ouvres-en une nouvelle.

## Utilisation

| Commande | Ce qui se passe |
|---|---|
| `/awodey-company <ta mission>` | Le CEO confie la mission à 1 à 4 employés et te rend le résultat |
| `/awodey-company brief` | Résumé : fait hier, à valider, prévu aujourd'hui |
| `/awodey-company meeting` | Réunion de la semaine : les erreurs deviennent des leçons, relues avant chaque tâche |
| `/awodey-company office` | Le bureau : `company/office.html`, à ouvrir dans le navigateur |

Pour le résumé automatique à 8h (macOS ou Linux, ordinateur allumé), ajoute cette ligne avec `crontab -e` :

```
0 8 * * * cd /chemin/du/projet && claude -p "/awodey-company brief" --allowedTools "Read,Write,Bash(python3:*)"
```

## L'équipe

- **Direction** : directeur général (CEO)
- **Recherche** : tendances, concurrents, données
- **Contenu** : accroches, scripts, textes
- **Studio** : design, montage, développement
- **Croissance** : publication, communauté, ventes
- **Support et finance** : support client, finance

Chaque employé est un simple fichier texte dans `.claude/agents/`. Tu peux le modifier.

## À savoir

- Le skill est gratuit (licence MIT), mais Claude Code demande un compte Claude payant ou une clé API, et chaque employé consomme des tokens. Le CEO en utilise donc le moins possible.
- Les employés préparent, toi tu valides : rien n'est publié, envoyé ou payé tout seul.
- Le niveau d'un employé monte avec les livrables acceptés et les leçons apprises.

Créé par Awodey AI (Instagram : awodey.ai). Projet indépendant, sans lien avec Anthropic.
