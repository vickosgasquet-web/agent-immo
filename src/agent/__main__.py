"""Point d'entrée : python -m agent <commande>

Commandes disponibles (étape 2) :
  exemples   génère docs/exemples-calculs.md (2 biens fictifs, calculs vérifiables)
  fiches-marche  régénère data/marches/<ville>.md depuis les .yaml + synthese-zones.md
  rapport    docs/rapport-selection-<date>.pdf (méthode + meilleures annonces ; nécessite node + playwright)
  veille-figaro  lit les annonces Figaro Immobilier Béziers (≤ 90 k€, agrégateur d'agences) → nouveaux YAML
  veille-orpi  lit les annonces Orpi Béziers (≤ 130 k€) et crée les YAML des nouvelles
  verifier-liens  teste les URL Orpi/agences : annonce disparue → « retirée »
  retraits   <fichier> : marque retirées les annonces Jinka absentes de la liste active
  opportunites docs/opportunites-dvf.md : où se vendent les biens qui s'autofinanceraient (DVF)
  partage    docs/partage/annonces-<date>.html : page autonome à envoyer (fiches intégrées, sans lien GitHub)
  selection  recopie favoris ★ / masquées 🗑 de la page Google → data/favoris.txt, data/masquees.txt
  dashboard  régénère dashboard/index.html (+ partage.html pour la page Google) depuis data/annonces.json
  run        analyse data/annonces/*.yaml → fiches/ + data/annonces.json + résumé (dashboard : étape 6)
"""
from __future__ import annotations

import sys
from pathlib import Path
from datetime import date

import yaml

from agent.calculs.cashflow import Bien, analyser
from agent.calculs.stress import executer_stress
from agent.config import RACINE, charger
from agent.rapport import bloc_financier

EXEMPLES = [
    ("Exemple 1 — T2 meublé 45 m², Béziers (FICTIF)",
     Bien(prix=85_000, surface=45, loyer_mensuel=520, charges_copro_annuelles=900,
          taxe_fonciere_annuelle=750, travaux=5_000, travaux_haut=9_000, mobilier=6_000, vacance_mois=1)),
    ("Exemple 2 — Studio meublé étudiant 25 m², Nîmes (FICTIF)",
     Bien(prix=60_000, surface=25, loyer_mensuel=400, charges_copro_annuelles=600,
          taxe_fonciere_annuelle=450, travaux=3_000, travaux_haut=6_000, mobilier=4_000, vacance_mois=1.5)),
]


def exemples() -> str:
    h = charger()
    profil = yaml.safe_load((RACINE / "config" / "profil.yaml").read_text(encoding="utf-8"))
    apport, reserve = profil["apport"]["total"], profil["apport"]["reserve_securite"]
    out = [f"# Exemples de calculs — générés le {date.today().isoformat()}", "",
           "> Biens **fictifs** servant uniquement à vérifier les calculs. Aucune donnée de marché réelle.",
           f"> Hypothèses : `config/profil.yaml` et `config/parametres.yaml` (TMI {h.tmi:.0%}, "
           f"PS LMNP {h.ps_lmnp:.1%}, taux {h.taux_credit:.2%} sur {h.duree_annees} ans).", ""]
    for titre, b in EXEMPLES:
        out += [f"## {titre}", "", bloc_financier(analyser(b, h), executer_stress(b, h), h, apport, reserve)]
    titre, b = EXEMPLES[0]
    ha = h.avec(gestion_agence=True)
    out += ["## Variante de l'exemple 1 — gestion par agence (10 % des loyers encaissés)", "",
            bloc_financier(analyser(b, ha), executer_stress(b, ha), ha, apport, reserve)]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "aide"
    if cmd == "exemples":
        chemin = RACINE / "docs" / "exemples-calculs.md"
        chemin.parent.mkdir(exist_ok=True)
        chemin.write_text(exemples(), encoding="utf-8")
        print(f"Écrit : {chemin.relative_to(RACINE)}")
        return 0
    if cmd == "fiches-marche":
        from agent.marche.rendu import fiche, synthese_zones
        h = charger()
        marches = []
        for f in sorted((RACINE / "data" / "marches").glob("*.yaml")):
            m = yaml.safe_load(f.read_text(encoding="utf-8"))
            marches.append(m)
            if "en_bref" in m:
                f.with_suffix(".md").write_text(fiche(m, h), encoding="utf-8")
        (RACINE / "data" / "marches" / "synthese-zones.md").write_text(synthese_zones(marches, h), encoding="utf-8")
        print(f"{len(marches)} fiches traitées, synthese-zones.md écrit")
        return 0
    if cmd == "rapport":
        import subprocess
        from agent.rapport_pdf import generer as gen_rapport
        h, pdf = gen_rapport()
        subprocess.run(["node", str(RACINE / "scripts" / "html_vers_pdf.js"), str(h), str(pdf)], check=True)
        print(f"Rapport : {pdf.relative_to(RACINE)}")
        return 0
    if cmd == "veille-figaro":
        from agent.veille.figaro import importer as imp_fig
        from agent.doublons import fusionner
        ids = imp_fig(RACINE)
        fus = fusionner("-figaro-")
        from agent.veille.photos import recuperer
        recuperer(ids=set(ids))
        print(f"{len(ids)} annonces Figaro Immobilier lues, {len(fus)} doublons fusionnés, {len(ids) - len(fus)} nouvelles")
        return 0
    if cmd == "veille-orpi":
        from agent.veille.orpi import importer
        from agent.doublons import fusionner
        ids = importer(RACINE)
        fus = fusionner("-orpi-")
        from agent.veille.photos import recuperer
        recuperer(ids=set(ids))
        print(f"{len(ids)} annonces Orpi lues, {len(fus)} doublons fusionnés, {len(ids) - len(fus)} nouvelles")
        return 0
    if cmd == "verifier-liens":
        from agent.veille.liens import verifier
        r = verifier()
        print(f"{r['verifiees']} annonces vérifiées, {len(r['retirees'])} retirées ({', '.join(r['retirees'])}), "
              f"{r['indeterminees']} indéterminées")
        return 0
    if cmd == "photos":
        from agent.veille.photos import recuperer
        from agent.veille.photos import ids_galerie, recuperer_galeries
        n1 = len(recuperer())
        g = recuperer_galeries(ids_galerie())
        print(f"{n1} vignettes principales ajoutées, {len(g)} galeries (jusqu'à 4 photos) ajoutées")
        return 0
    if cmd == "retraits":
        from agent.retraits import ids_jinka, marquer
        if len(argv) < 3:
            print("Usage : python -m agent retraits <fichier des URL Jinka encore en ligne>")
            return 1
        r = marquer(ids_jinka(Path(argv[2]).read_text(encoding="utf-8")))
        print(f"{len(r)} annonces marquées retirées : " + ", ".join(r))
        return 0
    if cmd == "opportunites":
        from agent.marche.opportunites import rapport as rap_opp
        out = RACINE / "docs" / "opportunites-dvf.md"
        out.write_text(rap_opp(["beziers", "nimes", "lunel"], charger()), encoding="utf-8")
        print(f"Écrit : {out.relative_to(RACINE)}")
        return 0
    if cmd == "selection":
        from agent.selection import synchroniser
        e = synchroniser()
        print(f"Page Google : {len(e['fav'])} favoris, {len(e['masq'])} masquées → data/favoris.txt, data/masquees.txt")
        return 0
    if cmd == "partage":
        from agent.dashboard import generer as gen_dash
        print(f"Version à partager : {gen_dash(partage=True).relative_to(RACINE)}")
        return 0
    if cmd in ("run", "dashboard"):
        from agent.dashboard import generer
        if cmd == "run":
            from agent.pipeline import passage
            print(passage())
        print(f"Tableau de bord : {generer().relative_to(RACINE)}")
        # Version sans lien GitHub, servie par la page Google (google/page/Code.gs).
        print(f"Version Google : {generer(partage=True, sortie=RACINE / 'dashboard' / 'partage.html').relative_to(RACINE)}")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
