# Sharikati AI

**شركة ديالك فيها 15 موظف كلهم AI، وسط Claude Code.**

Une entreprise de 15 employés IA dans Claude Code. Tu parles seulement au directeur général. Il choisit les bons employés, leur donne le travail, contrôle le résultat et te le rend.

## Installation

Il faut [Claude Code](https://code.claude.com/docs), Git et Python 3.8 ou plus récent.

**Le plus simple :** colle cette phrase dans Claude Code, il s'occupe de tout.

```
Installe ce skill dans le dossier .claude/skills/sharikati-ai de mon dossier utilisateur : https://github.com/Awodey-ai/sharikati-ai
```

**Ou dans un terminal** (macOS, Linux, PowerShell) :

```bash
git clone https://github.com/Awodey-ai/sharikati-ai "$HOME/.claude/skills/sharikati-ai"
```

Ensuite, **ouvre une nouvelle session** Claude Code dans le dossier de ton projet. Dans l'app Claude : onglet Code, session locale. Tape :

```
/sharikati-ai setup
```

Si Claude répond « Unknown skill », la session était déjà ouverte avant l'installation : ouvres-en une nouvelle.

## Utilisation

| Commande | Ce qui se passe |
|---|---|
| `/sharikati-ai <ta mission>` | Le CEO confie la mission à 1 à 4 employés et te rend le résultat |
| `/sharikati-ai brief` | Résumé : fait hier, à valider, prévu aujourd'hui |
| `/sharikati-ai meeting` | Réunion de la semaine : les erreurs deviennent des leçons, relues avant chaque tâche |
| `/sharikati-ai office` | Le bureau animé : `company/office.html`, à ouvrir dans le navigateur. Il s'actualise tout seul |
| `/sharikati-ai hire` | Recruter un nouvel agent spécialisé, avec ton accord |
| `/sharikati-ai costs` | Les tokens réellement consommés par mission, et une estimation en dollars |
| `/sharikati-ai stats` | Qualité et productivité : livrables acceptés, réussis du premier coup, durée, ta note |
| `/sharikati-ai schedule` | Programmer une mission récurrente (Windows, macOS, Linux) |
| `/sharikati-ai connect` | Utiliser les connecteurs que tu as déjà : Notion, Gmail, Google Drive, réseaux sociaux |

Au `setup`, l'entreprise s'adapte à ton secteur : e-commerce, restaurant, immobilier, formation, contenu, services, artisanat, tech, ou le tien.

**Résumé automatique chaque matin :** écris `/sharikati-ai schedule le brief tous les jours à 8h`. Il faut la commande `claude` (Claude Code pour le terminal), l'ordinateur allumé et ta session ouverte.

**Mettre à jour :** écris « Mets à jour le skill sharikati-ai dans mon dossier utilisateur avec git pull », puis ouvre une nouvelle session. Ton entreprise est gardée.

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
- Les tokens affichés sont lus dans les journaux de Claude Code sur ton ordinateur, et rien n'est envoyé ailleurs. Les dollars sont une estimation au tarif API : avec un abonnement, une mission compte dans tes limites d'usage. Si le journal est introuvable, le bureau affiche « non mesuré ».
- Tous les départements lisent la même mémoire (`company/memory.md`). N'y mets pas de secret.
- Les missions programmées écrivent seulement les livrables et le résumé, dans `company/`, et n'ont accès à aucun connecteur.
- Les employés préparent, toi tu valides : rien n'est publié, envoyé ou payé tout seul.
- Le niveau d'un employé monte avec les livrables acceptés et les leçons apprises.

Créé par Awodey AI (Instagram : awodey.ai). Projet indépendant, sans lien avec Anthropic.
