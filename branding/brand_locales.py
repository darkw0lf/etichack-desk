#!/usr/bin/env python3
"""Rebrande une liste ciblée de chaînes traduites (GLPI -> Etichack Desk).

Usage : python3 brand_locales.py <dossier locales du fork>
Seules les chaînes d'identité du produit sont touchées ; les chaînes techniques
(agent GLPI, marketplace, version GLPI, intégrité du code...) restent intactes.
"""
import os
import re
import sys

import polib

BRAND = "Etichack Desk"
LANGS = ["fr_FR", "fr_BE", "fr_CA", "en_GB", "en_US"]
MSGIDS = {
    "Installation or update of GLPI",
    "Choose 'Install' for a completely new installation of GLPI, or select "
    "'Upgrade' to update your version of GLPI from an earlier version.",
    "GLPI setup",
    "The GLPI database must be configured and installed.",
    "Use GLPI",
    "GLPI update",
    "%s wants to access your GLPI account",
    "Use GLPI in mode",
    "User not authorized to connect in GLPI",
    "Contact your GLPI admin!",
    "Go back to GLPI",
    "Default language of GLPI",
    "Checking of the compatibility of your environment with the execution of GLPI",
    "Authentication on GLPI database",
    "GLPI internal database",
}


def main(locales_dir):
    for lang in LANGS:
        po_path = os.path.join(locales_dir, f"{lang}.po")
        if not os.path.exists(po_path):
            continue
        po = polib.pofile(po_path, wrapwidth=79)
        changed = 0
        for entry in po:
            if entry.msgid not in MSGIDS:
                continue
            base = entry.msgstr or entry.msgid
            # "de GLPI" -> "d'Etichack Desk" en français
            new = re.sub(r"\bde\s+GLPI", "d'" + BRAND, base).replace("GLPI", BRAND)
            if new != entry.msgstr:
                entry.msgstr = new
                if "fuzzy" in entry.flags:
                    entry.flags.remove("fuzzy")
                changed += 1
        # Les .po restent ceux de l'upstream (fusions sans conflit) :
        # seuls les .mo compilés portent le rebranding.
        po.save_as_mofile(os.path.join(locales_dir, f"{lang}.mo"))
        print(f"{lang}: {changed} chaînes rebrandées")


if __name__ == "__main__":
    main(sys.argv[1])
