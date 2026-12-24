"""Case 1 deliverables, in French: the PowerPoint deck (and its PDF) and the one-page memo PDF.

Every number is read from tables/ (written by diagnostic.py). Nothing is typed by hand.
Run from the repository root, after diagnostic.py:
    python case_01_who_leaves/build_deliverables.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

CASE = Path(__file__).resolve().parent
ROOT = CASE.parent
sys.path.insert(0, str(ROOT / "scripts" / "support"))
from livrables import NAVY, ORANGE, GREY, build_deck, build_memo, chart_png, num, pct  # noqa: E402

T, OUT = CASE / "tables", CASE / "livrables"

g = pd.read_csv(T / "churn_by_group.csv").set_index(["dimension", "group"])
eq = pd.read_csv(T / "churn_at_equal_contract.csv").set_index(["Contract", "dimension", "group"])
pg = pd.read_csv(T / "priority_groups.csv")
why = pd.read_csv(T / "why_checks.csv")


def w(check, group):
    return why[(why.check == check) & (why.group.astype(str) == str(group))].value.iloc[0]


contract = g.loc["Contract"]
customers, churners = contract.customers.sum(), contract.churners.sum()
mtm, one, two = contract.loc["Month-to-month"], contract.loc["One year"], contract.loc["Two year"]
tenure = g.loc["tenure_band"]
y1 = tenure.loc["0-12 months"]
fiber = g.loc["InternetService"].loc["Fiber optic"]
echeck = g.loc["payment"].loc["Electronic check"]
top3 = pg.iloc[:3]
grp1, grp2, grp3 = top3.iloc[0], top3.iloc[1], top3.iloc[2]
long_term = one.customers + two.customers
long_term_rate = (one.churners + two.churners) / long_term
mtm_fiber = eq.loc[("Month-to-month", "InternetService", "Fiber optic")]
mtm_dsl = eq.loc[("Month-to-month", "InternetService", "DSL")]
gone1, gone2, gone6 = (w("first-year leavers gone by month", m) for m in (1, 2, 6))
fib_eq, dsl_eq = w("fiber vs DSL at equal profile", "fiber"), w("fiber vs DSL at equal profile", "DSL")
premium = w("fiber premium over DSL for the same package (USD)", "median")
ech_eq, oth_eq = w("e-check vs others at equal profile", "electronic check"), w("e-check vs others at equal profile", "other methods")
oth_all = (g.loc["payment"].churners.sum() - echeck.churners) / (g.loc["payment"].customers.sum() - echeck.customers)

SRC = ("Source : IBM, échantillon public Telco Customer Churn (7 043 clients, une photographie, montants en dollars US) ; "
       "calculs de l'auteur.")
FOOT = "Rétention télécom | données publiques IBM Telco | décembre 2026"
GROUPS = ["1. Fibre sans engagement, 1re année, sans option de protection",
          "2. Fibre sans engagement, 1re année, avec au moins une option",
          "3. Fibre sans engagement, après la 1re année"]

spec = {
    "meta": {"title": "Rétention télécom : où agir en premier", "author": "Ronald Oladé Dossou-Kohi", "footer": FOOT},
    "slides": [
        {"type": "title",
         "title": "Rétention télécom : mettre le budget sur la fibre sans engagement, dès la première année",
         "subtitle": f"Diagnostic des départs sur {num(customers)} clients d'un opérateur : qui part, quand, "
                     "et où agir en premier",
         "note": "Étude personnelle sur données publiques, réalisée comme une mission de conseil fictive. "
                 "Ronald Oladé Dossou-Kohi, décembre 2026."},
        {"type": "stats", "title": "Quatre chiffres résument le diagnostic",
         "stats": [
             {"value": pct(mtm.churn_rate), "label": f"des clients sans engagement sont partis, contre {pct(one.churn_rate)} avec un contrat d'un an", "tone": "focus"},
             {"value": pct(y1.churn_rate), "label": f"des clients dans leur première année sont partis, contre {pct(tenure.loc['49-72 months'].churn_rate)} après quatre ans", "tone": "focus"},
             {"value": pct(top3.share_of_churners.sum()), "label": f"des départs viennent de 3 groupes de clients fibre sans engagement, soit {pct(top3.share_of_customers.sum())} des clients", "tone": "nuit"},
             {"value": pct(top3.share_of_monthly_charges_lost.sum()), "label": "du revenu mensuel perdu vient de ces trois groupes", "tone": "nuit"},
         ],
         "takeaway": "Le budget de rétention du trimestre doit aller aux clients fibre sans engagement, et surtout "
                     "à ceux de la première année : c'est là que se jouent les départs."},
        {"type": "twocol", "title": "La question du marketing et le périmètre",
         "left": {"heading": "Questions", "bullets": [
             "Qui part, et dans quelle proportion ?",
             "À quel moment de la vie du client ?",
             "Pourquoi ces clients partent-ils ?",
             "Où mettre le budget de rétention en premier ?"]},
         "right": {"heading": "Périmètre et sources", "bullets": [
             f"{num(customers)} clients, dont {num(churners)} partis ({pct(churners / customers, 1)})",
             "Contrat, ancienneté, services, options, mode de paiement, facture",
             "Une photographie d'une entreprise fictive de Californie, fournie par IBM",
             "Taux comparés avec un intervalle de confiance à 95 %"]},
         "source": SRC},
        {"type": "chart", "title": "Le contrat sépare les clients : sans engagement, plus de quatre sur dix partent",
         "chart": {"kind": "bar", "pct": True, "labels": ["Sans engagement", "Contrat d'un an", "Contrat de deux ans"],
                   "series": [{"name": "Taux de départ", "values": [round(x, 3) for x in (mtm.churn_rate, one.churn_rate, two.churn_rate)]}],
                   "highlight": ["Sans engagement"]},
         "heading": "Ce qu'il faut retenir",
         "bullets": [f"{pct(mtm.churners / churners)} des départs sont des clients sans engagement.",
                     f"La première année est la période à risque : {pct(y1.churn_rate)} de départs, et {pct(y1.churners / churners)} de tous les départs.",
                     f"Le risque de la première année tient aussi chez les clients sans engagement : {pct(eq.loc[('Month-to-month', 'tenure_band', '0-12 months')].churn_rate)} contre {pct(eq.loc[('Month-to-month', 'tenure_band', '49-72 months')].churn_rate)} après quatre ans."],
         "source": SRC},
        {"type": "chart", "title": "À contrat égal, les clients fibre partent nettement plus que les clients ADSL",
         "chart": {"kind": "bar", "pct": True, "labels": ["Sans engagement", "Contrat d'un an", "Contrat de deux ans"],
                   "series": [{"name": "ADSL", "values": [round(eq.loc[(c, "InternetService", "DSL")].churn_rate, 3) for c in ("Month-to-month", "One year", "Two year")], "tone": "nuit"},
                              {"name": "Fibre", "values": [round(eq.loc[(c, "InternetService", "Fiber optic")].churn_rate, 3) for c in ("Month-to-month", "One year", "Two year")], "tone": "focus"}]},
         "heading": "Ce qu'il faut retenir",
         "bullets": [f"Sans engagement : {pct(mtm_fiber.churn_rate)} de départs pour la fibre, {pct(mtm_dsl.churn_rate)} pour l'ADSL.",
                     f"À profil égal (contrat, ancienneté, options, paiement), l'écart reste : {pct(fib_eq)} contre {pct(dsl_eq)}.",
                     f"Pour le même bouquet, la fibre coûte environ {num(premium)} $ de plus par mois : le fichier ne sépare pas le service de son prix."],
         "source": SRC},
        {"type": "table", "title": f"Trois groupes font {pct(top3.share_of_churners.sum())} des départs avec {pct(top3.share_of_customers.sum())} des clients",
         "header": ["Groupe", "Clients", "Taux de départ", "Départs", "Part des départs", "Part du revenu perdu"],
         "colW": [3.7, 0.9, 1.1, 0.9, 1.2, 1.2],
         "rows": [[GROUPS[i], num(r.customers), pct(r.churn_rate, 1), num(r.churners), pct(r.share_of_churners), pct(r.share_of_monthly_charges_lost)]
                  for i, (_, r) in enumerate(top3.iterrows())]
                 + [["Total des trois groupes", num(top3.customers.sum()), pct(top3.churners.sum() / top3.customers.sum(), 1),
                     num(top3.churners.sum()), pct(top3.share_of_churners.sum()), pct(top3.share_of_monthly_charges_lost.sum())]],
         "source": SRC + f" Options de protection : sécurité en ligne, sauvegarde, protection de l'appareil, assistance technique."},
        {"type": "chart", "title": "Les départs de la première année arrivent très tôt : près de la moitié dans les deux premiers mois",
         "chart": {"kind": "bar", "pct": True, "labels": ["Au 1er mois", "À 2 mois", "À 6 mois"],
                   "series": [{"name": "Part des départs de la 1re année déjà partis", "values": [round(x, 3) for x in (gone1, gone2, gone6)]}],
                   "highlight": ["À 2 mois"]},
         "heading": "Ce qu'il faut retenir",
         "bullets": ["Appeler au 3e mois, c'est trop tard : près de la moitié de ces départs ont déjà eu lieu.",
                     "Les options d'assistance et de sécurité vont avec le fait de rester, à ancienneté égale : à tester.",
                     f"Le chèque électronique est surtout un marqueur de profil : à profil égal, l'écart passe de {num((echeck.churn_rate - oth_all) * 100)} à {num((ech_eq - oth_eq) * 100)} points."],
         "source": SRC + " Pourcentages cumulés, calculés sur les clients partis pendant leur première année."},
        {"type": "table", "title": "Quatre actions, à tester avant de les généraliser",
         "header": ["Action", "Pour qui", "Délai", "Indicateur de suivi"],
         "colW": [4.4, 1.7, 1.0, 1.9],
         "rows": [[f"1. Appeler les clients actifs du profil du groupe 1 ({num(grp1.customers - grp1.churners)} ici) et offrir un mois d'assistance ou de sécurité en ligne à la moitié tirée au hasard ; l'autre moitié sert de témoin", "Service client", "Ce mois", "Écart de départs entre les deux moitiés"],
                  ["2. Appeler les nouveaux clients fibre avant la fin du 1er mois, puis aux mois 2 et 6, avec un contrôle de la connexion ; un client sur cinq, tiré au hasard, sans appel", "Service client, réseau", "Dès la 2e semaine", "Départs des 2 premiers mois, appelés contre non appelés"],
                  [f"3. Proposer un contrat d'un an avec un avantage de prix à la moitié des clients actifs du groupe 3 ({num(grp3.customers - grp3.churners)} ici), l'autre moitié servant de témoin", "Marketing", "Ce trimestre", "Écart de départs entre les deux moitiés"],
                  ["4. Chercher la cause de la fibre : incidents et débits par client, et une question sur le motif de départ lors de la résiliation", "Réseau, service client", "3 mois", "Part des départs avec un motif"]],
         "fontSize": 11,
         "source": f"Ne pas dépenser de budget de rétention sur les contrats d'un et deux ans : {num(long_term)} clients, {pct(long_term_rate, 1)} de départs."},
        {"type": "bullets", "title": "Limites de l'étude et prochaines étapes",
         "bullets": [
             {"text": "Limites", "bold": True},
             "Entreprise fictive de Californie (échantillon IBM). IBM parle tantôt d'un mois, tantôt d'un trimestre : les taux comparent des groupes, ce ne sont pas des taux mensuels.",
             "Liens observés, pas des causes : les contrôles écartent certaines explications (la facture, le mode de paiement seul), sans prouver les autres.",
             "La méthode se transpose à d'autres marchés, pas les chiffres. En prépayé, il n'y a pas de contrat à résilier : il faut d'abord définir le départ, par exemple 90 jours sans recharge.",
             "L'effet de chaque action est inconnu tant qu'il n'est pas mesuré par un test.",
             {"text": "Prochaines étapes", "bold": True},
             "Cas 2 (publié) : qui appeler en premier.",
             "Cas 3 (prévu) : concevoir un essai avec groupe témoin pour savoir si l'offre retient."],
         "source": SRC},
    ],
}
build_deck(spec, OUT / "Retention_telecom_ou_agir_en_premier.pptx", "contenu_support_cas1.json")

# ------------------------------------------------------------------ note
fig, ax = plt.subplots(figsize=(4.2, 2.6))
labels = ["Fibre sans engagement\n1re année, sans option", "Fibre sans engagement\n1re année, avec option",
          "Fibre sans engagement\naprès la 1re année", "Autres clients"]
rest = pg.iloc[3:]
rates = list(top3.churn_rate) + [rest.churners.sum() / rest.customers.sum()]
ax.barh(labels[::-1], [r * 100 for r in rates[::-1]], color=[NAVY, ORANGE, ORANGE, ORANGE], height=0.6)
for i, r in enumerate(rates[::-1]):
    ax.text(r * 100 + 1, i, f"{r * 100:.0f} %", va="center", fontsize=8, color=NAVY)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.tick_params(labelsize=7.5)
ax.set_xlabel("Taux de départ (%)", fontsize=7.5)
ax.set_xlim(0, 85)
fig.tight_layout()

build_memo(
    OUT / "Note_retention_telecom.pdf",
    title="Note : où agir en premier pour réduire les départs",
    topic="Rétention des clients", date="13 décembre 2026",
    to="Direction marketing, opérateur télécom (mission fictive)",
    sender="Ronald Oladé Dossou-Kohi, analyste",
    subject="Où mettre le budget de rétention du trimestre",
    bottom_line=(f"Mettre le budget sur les clients fibre sans engagement, et d'abord sur ceux de la première année. "
                 f"Ils sont {num(top3.customers.sum())}, soit {pct(top3.share_of_customers.sum())} des clients, et font "
                 f"<b class=\"o\">{pct(top3.share_of_churners.sum())} des départs</b> et {pct(top3.share_of_monthly_charges_lost.sum())} du revenu mensuel perdu."),
    findings=[
        ("Le contrat sépare les clients.", f"{pct(mtm.churn_rate)} des clients sans engagement sont partis, contre {pct(one.churn_rate)} "
         f"avec un contrat d'un an et {pct(two.churn_rate)} avec deux ans. Ils font {pct(mtm.churners / churners)} des départs."),
        ("La première année est la période à risque, et les départs arrivent tôt.", f"{pct(y1.churn_rate)} des clients de la "
         f"première année sont partis ; parmi ceux qui sont partis, {pct(gone2)} l'ont fait dans les deux premiers mois."),
        ("La fibre perd plus de clients, à contrat égal.", f"Sans engagement, {pct(mtm_fiber.churn_rate)} contre {pct(mtm_dsl.churn_rate)} "
         f"pour l'ADSL. Pour le même bouquet, elle coûte environ {num(premium)} $ de plus par mois : le fichier ne dit pas si c'est le "
         "service ou le prix. Le chèque électronique, lui, est surtout un marqueur de profil."),
    ],
    chart=chart_png(fig),
    chart_caption="Taux de départ des trois groupes prioritaires et des autres clients.",
    recommendations=[
        ("Ce mois :", f"appeler les clients actifs qui ont le profil du groupe le plus à risque ({pct(grp1.churn_rate)} de départs : fibre, "
         "sans engagement, première année, sans option) et offrir un mois d'assistance ou de sécurité en ligne à la moitié tirée au hasard ; "
         "l'autre moitié sert de témoin."),
        ("Dès la 2e semaine :", "appeler les nouveaux clients fibre avant la fin du premier mois, puis aux mois 2 et 6, "
         "avec un contrôle de la connexion ; un client sur cinq, tiré au hasard, n'est pas appelé pour mesurer l'effet."),
        ("Ce trimestre :", f"proposer un contrat d'un an avec un avantage de prix à la moitié des clients fibre actifs plus anciens "
         "du groupe 3\u00a0; l'autre moitié sert de témoin pour mesurer l'effet."),
        ("Chercher la cause de la fibre :", "incidents et débits par client, et une question sur le motif de départ à la résiliation."),
    ],
    base_and_limits=(f"Échantillon public IBM Telco : {num(customers)} clients, une photographie, montants en dollars US, entreprise fictive de Californie. "
                     "IBM parle tantôt d'un mois, tantôt d'un trimestre : les taux comparent des groupes, ce ne sont pas des taux mensuels. "
                     "En prépayé, il faut d'abord définir le départ. Liens observés, pas des causes ; l'effet des actions reste à mesurer par un test. "
                     f"Ne pas dépenser de budget de rétention sur les contrats d'un et deux ans ({pct(long_term_rate, 1)} de départs). "
                     "Analyse et code : github.com/Oladk/telco-churn-analysis."),
)
print("Livrables écrits dans", OUT)
