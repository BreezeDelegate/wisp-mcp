<img src="docs/assets/banner.fr.webp" alt="Wisp MCP" width="100%">

Parle à ton serveur de jeu depuis Claude. Tu demandes « pourquoi le serveur a planté cette nuit ? », il ouvre les logs et te dit ce qu'il a trouvé.

Ça marche avec les hébergeurs qui utilisent le panel WISP, pour Rust, Minecraft ou un autre jeu. Les hébergeurs changent souvent le logo et les couleurs, donc si tu as un doute, regarde [comment reconnaître WISP](docs/panel-recognition.md) (en anglais).

## L'installer dans Claude

C'est pour l'application Claude sur Windows. Pas besoin de terminal.

1. Télécharge le fichier `.mcpb` dans [Releases](https://github.com/BreezeDelegate/wisp-mcp/releases/latest).
2. Dans Claude, ouvre les paramètres, puis la page de l'application de bureau (Desktop app). À côté de Extensions, choisis Manage, puis Advanced settings, puis Install Extension, et prends le fichier. Les noms peuvent être traduits chez toi.
3. Remplis l'adresse de ton panel et ta clé.

Le premier démarrage peut prendre une minute, parce qu'il faut télécharger Python et quelques bibliothèques.

## Ton adresse et ta clé

L'adresse, c'est le début de ce qu'affiche ton navigateur quand le panel est ouvert, par exemple `https://panel.example.com`. Ne mets rien de ce qui vient après.

Pour la clé, clique sur ton profil dans le panel et ouvre Security Controls. Crée une clé et copie-la tout de suite, elle peut n'être affichée qu'une fois. Si tu ne trouves pas, demande à ton hébergeur comment créer une clé « WISP Client API ».

Cette clé vaut un mot de passe. Mets-la dans les réglages de l'extension, jamais dans la conversation.

L'identifiant du serveur (server ID) est facultatif. C'est le petit code après `/server/` dans l'adresse.

## Ensuite, demande

- « Mon serveur tourne bien ? Regarde la mémoire et le processeur. »
- « Lis les derniers logs et dis-moi pourquoi ce plugin ne charge pas. »
- « Change le nom du serveur dans la config, et garde une copie du fichier avant. »

Les deux premières marchent tout de suite. Pour la troisième, il faut autoriser les changements de fichiers.

## Ce qu'il peut casser

Au départ, il peut seulement regarder. Il ne change rien tant que tu n'as pas activé un interrupteur dans les réglages de l'extension : fichiers, commandes console, démarrage et arrêt, sauvegardes, bases de données ou réglages du serveur.

Supprimer un fichier, restaurer une sauvegarde, changer le mot de passe d'une base, forcer l'arrêt ou mettre à jour le serveur demande en plus un deuxième interrupteur, « Allow destructive operations ». Laisse-le éteint la plupart du temps.

Ce deuxième interrupteur ne couvre pas tout. Si tu autorises les fichiers, il peut écraser une config. Si tu autorises la console, il peut lancer toutes les commandes qu'elle accepte, y compris une qui efface des données. Fais une sauvegarde avant.

Tout ce que l'IA lit arrive dans ta conversation, y compris les mots de passe écrits dans les fichiers de config.

## ChatGPT, Claude Code et les autres

Il marche aussi avec [d'autres applications d'IA](docs/clients.md), ou depuis [un petit serveur Linux qui reste allumé](docs/vps.md). Tous les réglages sont dans [operations](docs/operations.md). Ces pages sont en anglais.

La liste complète des outils est sur [Glama](https://glama.ai/mcp/servers/BreezeDelegate/wisp-mcp).

## Tu es hébergeur ?

Tu peux donner à tes clients une version avec l'adresse de ton panel déjà remplie. Regarde [la page pour les hébergeurs](docs/hosts.fr.md).

## Un souci ?

[Écris-le ici](https://github.com/BreezeDelegate/wisp-mcp/issues), avec le message affiché. Cache d'abord ta clé et tes mots de passe.

---

[Read in English](README.md). Gratuit, usage commercial compris, sous licence [Apache 2.0](LICENSE). Outil non officiel, sans lien avec WISP.
