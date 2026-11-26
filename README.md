![Etichack Desk](public/pics/logos/logo-GLPI-250-black.png)

# Etichack Desk

**Etichack Desk** est un fork rebrandé de [GLPI](https://glpi-project.org/) 12.0.2, l'outil libre de gestion de parc et de service desk (ITIL). Il est maintenu par [Etichack](https://etichack.com/) — Pascal Sené, formateur et consultant cybersécurité.

Fonctionnellement, c'est GLPI 12.0.2 à l'identique : seule l'identité visuelle change. Les plugins, l'agent GLPI, l'API et les mises à jour de schéma restent compatibles.

## Ce qui diffère de GLPI

| Élément | Modification |
|---|---|
| Nom de l'application | `app_name` = « Etichack Desk » (titre des onglets, 2FA, pied des notifications) |
| Logos et favicon | Remplacés (mêmes noms de fichiers, donc aucun CSS à toucher). Sources SVG dans `public/pics/logos/sources/` |
| Thème | Nouvelle palette **Etichack** (bleu nuit `#0f2a3d` + teal `#14b8a6`), thème par défaut des nouvelles installations |
| Pied de page / À propos | « Etichack Desk · basé sur GLPI x.y.z Copyright Teclib' and contributors » |
| Sujet des mails | Étiquette par défaut `[Etichack Desk #0000123]` au lieu de `[GLPI #0000123]` (les réponses aux anciens mails `[GLPI #…]` restent reconnues par le collecteur) |
| Exports PDF | Créateur, auteur et pied de page au nom d'Etichack Desk |
| Traductions | 15 chaînes d'identité rebrandées (installation, connexion, « Utiliser Etichack Desk »…) en `fr_FR`, `fr_BE`, `fr_CA`, `en_GB`, `en_US` — uniquement dans les `.mo` compilés |

Les mentions techniques qui désignent réellement GLPI (agent GLPI, version de GLPI, marketplace, GLPI Network, intégrité du code) sont volontairement conservées.

## Installation

Identique à GLPI 12 : voir [INSTALL.md](INSTALL.md) et la [documentation GLPI](https://glpi-install.readthedocs.io/).

```bash
php bin/console db:install -H <hôte> -d <base> -u <utilisateur> -p <mot_de_passe> -L fr_FR
```

Pour une instance existante déjà installée avec un autre thème : *Configuration > Générale > Personnalisation > Palette* → **Etichack**.

## Suivre les nouvelles versions de GLPI

Le premier commit (`upstream/12.0.2`) est l'archive officielle non modifiée. Pour passer à une version ultérieure :

```bash
git checkout -b upstream-next upstream/12.0.2
git rm -rq . && tar xzf glpi-<version>.tgz --strip-components=1
git add -A && git commit -m "Import GLPI <version>" && git tag upstream/<version>
git checkout main && git merge upstream-next
# Puis réappliquer ce qui est généré :
python3 branding/brand_locales.py locales           # traductions rebrandées
python3 branding/make_logo.py public/pics           # si GLPI a modifié ses logos
php bin/console build:compile_scss --file=css/core_palettes
php bin/console build:generate_code_manifest        # manifeste d'intégrité
```

## Scripts de branding

- `branding/make_logo.py` : génère tous les logos (SVG à texte vectorisé + PNG aux dimensions d'origine) et le favicon. Couleurs en tête de fichier. Nécessite `fonttools`, `rsvg-convert` et ImageMagick.
- `branding/brand_locales.py` : régénère les `.mo` avec les chaînes rebrandées. Nécessite `polib`.

## Licence et crédits

Etichack Desk est distribué sous **GNU GPL v3** (voir [LICENSE](LICENSE)), comme GLPI dont il dérive.

GLPI — Copyright (C) 2015-2026 Teclib' and contributors, Copyright (C) 2003-2014 INDEPNET Development Team. « GLPI » est une marque de Teclib' ; Etichack Desk n'est ni affilié à Teclib' ni approuvé par Teclib'. Le README d'origine est conservé dans [README.GLPI.md](README.GLPI.md).
