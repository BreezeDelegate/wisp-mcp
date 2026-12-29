# Vous êtes hébergeur ?

[In English](hosts.md)

Si vos clients utilisent le panel WISP, vous pouvez leur proposer Wisp MCP. Ils demandent à Claude pourquoi leur serveur a planté, et il lit les logs pour eux.

C'est gratuit, usage commercial compris, sous licence [Apache 2.0](../LICENSE). Vous n'avez pas d'autorisation à demander.

## Donner à vos clients une version avec votre adresse

1. Téléchargez le fichier `.mcpb` dans [Releases](https://github.com/BreezeDelegate/wisp-mcp/releases/latest), et [host_bundle.py](../scripts/host_bundle.py). Il faut Python 3.11 ou plus récent.
2. Lancez ceci avec votre adresse et votre nom :

   ```bash
   python host_bundle.py wisp-mcp-X.Y.Z.mcpb https://panel.example.com --name "Mon Hébergeur"
   ```

3. Mettez le nouveau fichier, qui se termine par `-host.mcpb`, sur votre site ou dans vos pages d'aide.

Votre client l'installe comme expliqué dans le [README](../README.fr.md), et n'a plus qu'à coller sa propre clé. Ne mettez jamais de clé dans le fichier que vous distribuez.

Le fichier ne se met pas à jour tout seul. À chaque nouvelle version, refaites-en un.

## Ce que ça change chez vous

- Il tourne sur l'ordinateur de votre client et parle à votre panel avec la clé de ce client. Il ne peut rien faire de plus que ce que cette clé permet.
- Rien ne passe par un serveur à nous. Ce que l'IA lit part vers le service d'IA que votre client utilise.
- Il démarre en lecture seule. C'est votre client qui autorise chaque type de changement, voir [les interrupteurs](operations.md#switches) (en anglais).
- Il utilise l'API client de WISP. Si vous limitez les requêtes ou bloquez les clés, il suit ces limites.

Essayez-le d'abord sur un serveur de test. `wisp-mcp compatibility` vérifie que votre panel répond comme prévu, sans rien changer.

## Ce qu'on vous demande

Gardez les fichiers `LICENSE` et `NOTICE`, et signalez-le si vous avez modifié le code. C'est ce que demande la licence. Un lien vers cette page fait plaisir, sans être obligatoire.

Vous pouvez dire que votre extension est basée sur Wisp MCP. Ne la présentez pas comme un produit officiel de WISP : ce projet n'a aucun lien avec WISP.

Il n'y a ni garantie ni support assuré. S'il vous faut une adaptation, [ouvrez une demande](https://github.com/BreezeDelegate/wisp-mcp/issues) et dites-nous ce dont vos clients ont besoin.
