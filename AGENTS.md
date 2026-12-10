# AGENTS.md

Consignes pour un assistant IA qui travaille sur ce dépôt.

1. **Lire `README.md` en entier d'abord** : organisation et rôle de chaque fichier (section 3), décisions (15.2), procédures (15.3), pièges (section 11).
2. **Ce dépôt est public.** Ne jamais y mettre de secret, de jeton GitHub, de client secret d'agent, de nom de tenant interne ni de donnée client.
3. **Manifeste** : ne pas éditer la section `tests` à la main. Après toute modification de test, lancer `tx manifest sync` puis `tx manifest check`.
4. **Workflow** : modifier le test, l'essayer avec `pytest`, mettre à jour le manifeste, commit, push, puis **Refresh** de la connexion GitHub dans Tosca Cloud.
5. **Version du SDK** : figée dans `requirements.txt`. La changer impose de refaire `tx auth` sur le PC de l'agent.
6. **Agent** : ne pas supposer qu'il a le runner Pytest, la version 1.1.1511 ou plus, ni une connexion `tx auth` valable dans son dossier `authHome` (README, section 9).
7. Environnement : Windows, PowerShell. Python 3.10 ou plus, Node.js 20 ou plus, Chrome.
