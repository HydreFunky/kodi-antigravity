# Antigravity Kodi Repository

Dépôt officiel Kodi pour le skin **Antigravity** (*Matte Charcoal / Horizontal Strip*, optimisé vStream / PasteBin).

## Installation dans Kodi

1. Ouvrez **Paramètres → Gestionnaire de fichiers → Ajouter une source**.
2. Saisissez l'URL : `https://HydreFunky.github.io/kodi-antigravity/` et nommez la source `Antigravity`.
3. Allez dans **Extensions → Installer depuis un fichier Zip → Antigravity → `repository.antigravity-1.0.0.zip`**.
4. Allez dans **Extensions → Installer depuis un dépôt → Antigravity Repository → Apparence → Thème → Antigravity → Installer**.

## Publier une mise à jour

1. Modifiez les fichiers dans `skin.antigravity/` et incrémentez `version="..."` dans `skin.antigravity/addon.xml` (ex. `1.0.1`).
2. Lancez :
   ```bash
   python build_repo.py
   git add .
   git commit -m "Release skin.antigravity v1.0.1"
   git push
   ```
3. Kodi proposera automatiquement la mise à jour à tous les utilisateurs du dépôt.
