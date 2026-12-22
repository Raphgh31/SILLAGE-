# Version de bureau de Sillage

Python 3.11 ou plus récent. Depuis la racine, utiliser un nom de sortie neuf.

```
python reconstruire.py
python verifier.py
python bureau/assembler.py win32 Sillage-V15-Windows-x64
```

Le dernier script télécharge Electron 45.8.2 x64 depuis sa publication officielle et vérifie son SHA-256 avant extraction. Pour réutiliser une copie locale, ajouter `--archive chemin/vers/electron.zip`. Conserver les licences du moteur et les crédits audio. Le script produit un dossier autonome, un ZIP contrôlé et son empreinte. Décompresser le ZIP intégralement avant d’exécuter Sillage.exe. Le programme utilise un profil utilisateur local et ne dépend ni de Node ni de Python sur le PC du joueur.

Le jeu démarre sur le menu de la Vallée. Échap ou Start ouvre la pause. F11 ou Alt + Entrée bascule le plein écran. Les flèches changent la sélection et le paysage. Le bouton Quitter ferme l’application.

## Contrôle de développement sous Linux

```
python bureau/assembler.py linux /tmp/sillage-test
/tmp/sillage-test/Sillage --user-data-dir=/tmp/profil-sillage-test --remote-debugging-address=127.0.0.1 --remote-debugging-port=9337
```

Sur un poste avec bac à sable Chromium fonctionnel et session graphique, lancer ensuite `python bureau/controle.py` dans un second terminal avec Playwright et Chromium installés. Utiliser uniquement une instance de test dédiée. Le contrôle fait parcourir la vallée dans les deux sens, écrit trois captures dans le répertoire courant et les compare à Chromium. Fermer l’instance de test à la fin. Les options de débogage ne font pas partie de la distribution.

Voir [le suivi des priorités](../docs/archives/PRIORITES-V15.md) pour les limites de validation et la recette Windows.
