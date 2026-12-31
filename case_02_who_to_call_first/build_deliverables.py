"""Case 2 deliverables, in French: the PowerPoint deck (and its PDF) and the one-page memo PDF.

Numbers are read from tables/ (written by score.py). The two baselines that score.py only draws
(the case 1 rule and random calls, for 500 calls) are recomputed here from the raw file, the same way.
Run from the repository root, after score.py:
    python case_02_who_to_call_first/build_deliverables.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CASE = Path(__file__).resolve().parent
ROOT = CASE.parent
sys.path.insert(0, str(ROOT / "scripts" / "support"))
from livrables import build_deck, num, pct  # noqa: E402
from note_simple import BLUE, CLAIR, SIGNATURE, barres, build_note  # noqa: E402

T, OUT = CASE / "tables", CASE / "livrables"
CALLS = 500

cap = pd.read_csv(T / "capacity_curve.csv").set_index("calls")
cv = pd.read_csv(T / "cross_validation.csv")
test = pd.read_csv(T / "test_result.csv").set_index("method")
swap = pd.read_csv(T / "model_vs_rule.csv").set_index("group")
why = pd.read_csv(T / "why_checks.csv")
calls = pd.read_csv(T / "call_list_500.csv")
weights = pd.read_csv(T / "score_ingredients.csv")

# Baselines for the 500 calls, as in score.py: the case 1 rule (ties broken by the bill) and random calls.
df = pd.read_csv(ROOT / "data" / "raw" / "telco_churn_brut.csv")
y = (df["Churn"] == "Yes").to_numpy()
PROTECTION = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"]
rule = ((df["Contract"] == "Month-to-month") & (df["InternetService"] == "Fiber optic")
        & (df["tenure"] <= 12) & (df[PROTECTION] == "No").all(axis=1)).to_numpy()
order = np.argsort(-(rule * 1000 + df["MonthlyCharges"].to_numpy() / 1000), kind="stable")
rule_500 = int(y[order[:CALLS]].sum())
random_500 = CALLS * y.mean()

model_500 = int(cap.loc[CALLS, "leavers_reached"])
predicted = calls.risk_score.sum()
gain = cv.caught_xgboost - cv.caught_rule
wins = int((gain > 0).sum())
t_model, t_rule, t_rand = (test.loc[m] for m in ("XGBoost", "Case 1 rule", "Random calls"))
kept = swap.loc["In the rule and in the model's calls"]
dropped = swap.loc["In the rule, dropped by the model"]
added = swap.loc["Added by the model, outside the rule"]


def w(question, measure, col="value"):
    return why[(why.question == question) & (why.measure == measure)][col].iloc[0]


auc_calls = w("Separating leavers from look-alikes", "AUC inside the calls")
opt = lambda m: w("Which option protects (MTM fiber, year 1)", m, "share_left")
no_sec = (calls.has_security_or_support == "no").mean()
by_risk = why[(why.question == "Order of the calls") & (why.measure == "by risk")].iloc[0]
by_rev = why[(why.question == "Order of the calls") & (why.measure == "by revenue at risk")].iloc[0]
# En usage réel, on appelle des clients encore actifs : part de partants attendue, par tranche d'appels
actifs = pd.read_csv(T / "capacity_curve_active.csv").set_index("calls")
valeur = pd.read_csv(T / "call_value.csv").set_index("calls")
essai = pd.read_csv(T / "test_size.csv").set_index("design").smallest_effect
att = valeur.expected_leavers
cout = valeur.max_cost_usd_if_10pct_kept
effet_1, effet_3 = essai["Case 2 list, 500 called and 125 not"], essai["Case 2 list, three months added"]


ic_model, ic_rule = (t_model.ci_low, t_model.ci_high), (t_rule.ci_low, t_rule.ci_high)
deja_partis = int((calls.left_in_snapshot == "yes").sum())

SRC = ("Source : IBM, échantillon public Telco Customer Churn (7 043 clients, une photographie, montants en dollars US) ; "
       "calculs de l'auteur.")
FOOT = "Appels de rétention | données publiques IBM Telco | décembre 2026"
NAMES = {"months with us": "Ancienneté", "contract": "Contrat", "internet": "Type d'internet", "monthly bill": "Montant de la facture",
         "payment": "Mode de paiement", "paperless billing": "Facture électronique", "online security": "Sécurité en ligne",
         "tech support": "Assistance technique"}
top_w = weights.head(8)

spec = {
    "meta": {"title": "Appels de rétention : qui appeler en premier", "author": "Ronald Oladé Dossou-Kohi", "footer": FOOT},
    "slides": [
        {"type": "title",
         "title": f"Appels de rétention : un score pour appeler d'abord les {CALLS} clients les plus à risque",
         "subtitle": "Score de départ construit, vérifié sur des clients mis de côté, et comparé à la règle simple du diagnostic",
         "note": "Étude personnelle sur données publiques, réalisée comme une mission de conseil fictive. "
                 "Ronald Oladé Dossou-Kohi, décembre 2026."},
        {"type": "stats", "title": "Le score joint plus de clients sur le départ que la règle simple",
         "stats": [
             {"value": num(model_500), "label": f"clients sur le départ joints en {CALLS} appels avec le score, contre {num(rule_500)} avec la règle simple", "tone": "bon"},
             {"value": pct(t_model.share_leavers), "label": f"des 100 appels du test final joignent un client sur le départ, contre {pct(t_rule.share_leavers)} avec la règle simple", "tone": "bon"},
             {"value": f"+{num(gain.mean() * 100)}", "label": f"clients sur le départ de plus pour 100 appels, en moyenne. Le score gagne {wins} comparaisons sur {len(gain)}", "tone": "bon"},
             {"value": num(predicted), "label": f"départs annoncés par le score sur ces {CALLS} appels. Il y en a eu {num(model_500)} : l'annonce s'est vérifiée", "tone": "nuit"},
         ],
         "takeaway": f"Le score fait mieux que la règle, avec une marge nette mais modeste. Il permet aussi de prévoir la charge : "
                     f"ce qu'il annonce se vérifie."},
        {"type": "process", "title": "Comment le score a été construit et vérifié",
         "steps": [
             {"h": "Mettre de côté", "t": "20 % des clients sont cachés dès le départ : ils servent au test final."},
             {"h": "Comparer", "t": f"Sur les 80 % restants, {len(gain)} tours de comparaison entre la règle, une régression logistique et XGBoost."},
             {"h": "Choisir", "t": "Règle fixée avant : garder la régression, plus simple, sauf net avantage de XGBoost. Vérification faite : les deux se valent."},
             {"h": "Tester", "t": "Le modèle choisi est jugé une seule fois sur les clients cachés.", "focus": True},
             {"h": "Vérifier", "t": "Un score de 0,6 veut-il dire 6 partants sur 10 ? Les annonces sont comparées à la réalité."}],
         "source": SRC},
        {"type": "chart", "title": f"En {CALLS} appels, le score joint {num(model_500)} partants, la règle {num(rule_500)}, le hasard {num(random_500)}",
         "chart": {"kind": "bar", "labels": ["Appels au hasard", "Règle du diagnostic", "Score"],
                   "series": [{"name": f"Partants joints en {CALLS} appels", "values": [round(random_500), rule_500, model_500]}],
                   "highlight": ["Score"]},
         "heading": "Ce qu'il faut retenir",
         "bullets": [f"Le score garde le cœur de la règle ({num(kept.customers)} clients, {pct(kept.share_left)} de partants) "
                     f"et en écarte {num(dropped.customers)} ({pct(dropped.share_left)}).",
                     f"Il ajoute {num(added.customers)} clients hors de la règle, très récents, dont {pct(added.share_left)} partent.",
                     f"Sur les seuls clients encore actifs, on attend {pct(att['1 to 500'])} de partants pour les {CALLS} premiers appels, "
                     f"{pct(att['501 to 750'])} pour les 250 suivants."],
         "source": SRC + " Scores calculés hors échantillon, pour chaque client."},
        {"type": "chart", "title": "Toutes les options ne protègent pas : seules l'assistance et la sécurité vont avec le fait de rester",
         "chart": {"kind": "barH", "pct": True,
                   "labels": ["Aucune option", "Protection de l'appareil seule", "Sauvegarde seule", "Sécurité en ligne seule", "Assistance technique seule"],
                   "series": [{"name": "Taux de départ", "values": [round(opt(m), 3) for m in ("no option", "DeviceProtection", "OnlineBackup", "OnlineSecurity", "TechSupport")]}],
                   "highlight": ["Sécurité en ligne seule", "Assistance technique seule"], "highlightTone": "bon"},
         "heading": "Ce qu'il faut retenir",
         "bullets": [f"Clients fibre sans engagement, première année : {pct(opt('TechSupport'))} de départs avec la seule assistance, "
                     f"{pct(opt('no option'))} sans option.",
                     f"{pct(no_sec)} des clients à appeler n'ont ni assistance ni sécurité : c'est l'option à offrir.",
                     "Petits groupes (30 et 48 clients) : un signal cohérent avec le diagnostic, à confirmer par un test."],
         "source": SRC + " Fibre sans engagement, première année."},
        {"type": "chart", "title": "Ce qui pèse dans le score : l'ancienneté et le contrat d'abord",
         "chart": {"kind": "barH", "pct": True, "labels": [NAMES.get(x, x) for x in top_w.input[::-1]],
                   "series": [{"name": "Part du score", "values": [round(v, 3) for v in top_w.share_of_score[::-1]]}],
                   "highlight": [NAMES["months with us"], NAMES["contract"]]},
         "heading": "Pourquoi il s'arrête là",
         "bullets": [f"Parmi les {CALLS} appelés, partants et non partants se ressemblent : même contrat, même facture, presque tous en fibre.",
                     f"Dans la liste, le score les distingue à peine (AUC de {num(auc_calls, 2)}, où 0,50 est un tirage à pile ou face).",
                     "Le fichier décrit le contrat, pas l'expérience du client : incidents réseau, appels au support ou baisse d'usage en diraient plus."],
         "source": SRC + f" {len(top_w)} premiers critères sur {len(weights)}. Le mode de paiement aide à classer les clients, pas à les retenir : c'est un marqueur de profil."},
        {"type": "table", "title": "Quatre actions",
         "header": ["Action", "Pour qui", "Délai", "Indicateur de suivi"],
         "colW": [4.6, 1.5, 1.0, 1.9],
         "rows": [[f"1. Chaque mois, calculer le score sur les clients actifs, appeler les {CALLS} premiers dans l'ordre et offrir un mois d'assistance ou de sécurité en ligne", "Équipe CRM", "Chaque mois", "Partants parmi les appelés"],
                  [f"2. Au-delà de {CALLS} appels, continuer seulement si l'appel coûte moins qu'il ne rapporte : au plus {num(cout['1 to 500'])} $ pour les {CALLS} premiers, {num(cout['501 to 750'])} $ pour les 250 suivants, si un partant sur dix reste un an", "Équipe CRM", "Mois suivant", "Coût d'un appel, partants retenus"],
                  ["3. Comparer chaque mois les départs annoncés aux départs réels, et ajouter au score les incidents réseau et les appels au support", "Équipe data", "Chaque mois", "Écart entre annoncés et réels"],
                  [f"4. Étendre la liste à {CALLS * 5 // 4} clients et en tirer 1 sur 5 au hasard, sans appel. Un seul tirage pour les deux cas : le groupe 1 du diagnostic est dans cette liste", "Équipe CRM, data", "Dès le 1er mois", "Écart de départs entre appelés et témoins"]],
         "fontSize": 11,
         "source": f"Classer par score fois facture joint {pct(by_rev.monthly_revenue_of_leavers_reached / by_risk.monthly_revenue_of_leavers_reached - 1, 1)} "
                   f"de revenu en plus, mais {num((by_risk.share_left - by_rev.share_left) * CALLS)} partants de moins sur {CALLS} appels."},
        {"type": "bullets", "title": "Limites de l'étude et prochaines étapes",
         "bullets": [
             {"text": "Limites", "bold": True},
             "Un score prévoit qui part, pas qui peut être retenu : certains clients partiront quoi qu'on leur dise.",
             "Entreprise fictive de Californie (échantillon IBM). IBM parle tantôt d'un mois, tantôt d'un trimestre : les taux comparent des groupes, ce ne sont pas des taux mensuels.",
             "En usage réel, le score se calcule sur les clients actifs. En prépayé, il n'y a pas de contrat à résilier : il faut d'abord définir le départ, par exemple 90 jours sans recharge.",
             "XGBoost et une régression bien réglée se valent (80,6 % et 81,8 % de partants parmi les appelés). Ses réglages viennent d'un premier essai sur tous les clients : le test est un peu moins indépendant.",
             {"text": "Prochaines étapes", "bold": True},
             "Cas 3 (prévu) : concevoir un essai avec groupe témoin pour savoir si l'offre retient. "
             f"En un mois, cet essai voit un effet d'au moins {num(effet_1 * 100)} points ; en trois mois cumulés, {num(effet_3 * 100)} points.",
             "Ajouter au score les incidents réseau et les appels au support, s'ils sont disponibles."],
         "source": SRC},
    ],
}
build_deck(spec, OUT / "Appels_de_retention_qui_appeler.pptx", "contenu_support_cas2.json")

# ------------------------------------------------------------------ note
suite = actifs.expected_leavers_last_250.loc[750:1500] * 100
part = pd.concat([pd.Series({CALLS: att['1 to 500'] * 100}), suite])
graphique = barres(
    [f"Les {CALLS} premiers"] + [f"Clients {num(k - 249)} à {num(k)}" for k in suite.index], list(part), [f"{v:.0f} sur 100" for v in part],
    couleurs=[BLUE if k <= CALLS else CLAIR for k in part.index], hauteur=1.95)

build_note(
    OUT / "Note_appels_de_retention.pdf",
    titre=f"Télécom : appeler chaque mois les {CALLS} clients les plus près de partir, et bien calculer avant d'en appeler plus",
    qui=SIGNATURE + "J'ai construit une formule qui estime le risque de départ de chaque client, puis je l'ai vérifiée sur des clients mis de côté. Outils : Python, Excel.",
    question=f"Un opérateur télécom (exemple fictif d'IBM) a perdu un client sur quatre. Son équipe peut appeler {CALLS} clients par mois pour les convaincre de rester. "
             "Lesquels choisir, et serait-il utile d'en appeler davantage ?",
    reponse=f"<b>Appeler les {CALLS} clients que la formule juge les plus risqués.</b> Sur 100 d'entre eux, environ {num(att['1 to 500'] * 100)} devraient partir. "
            f"Du {CALLS + 1}e au 750e client, c'est {num(att['501 to 750'] * 100)} sur 100, et cela continue de baisser. Plus on descend dans la liste, plus on appelle des gens qui seraient restés de toute façon.",
    graphique_titre="Sur 100 clients appelés, combien devraient partir ? (clients encore abonnés, du plus au moins risqué)",
    graphique=graphique,
    constats=[
        ("La formule trouve bien ceux qui partent.", f"Je l'ai essayée sur des clients dont on connaît déjà la suite. Parmi les 100 qu'elle jugeait les plus risqués, {num(t_model.leavers_reached)} étaient partis, contre {num(t_rand.leavers_reached)} au hasard. "
         f"Dans la vraie liste, on tombe à {num(att['1 to 500'] * 100)}, car une partie des clients les plus fragiles a déjà quitté l'opérateur."),
        ("Une règle simple marche aussi, mais un peu moins bien :", f"{num(t_rule.leavers_reached)} partis sur 100, contre {num(t_model.leavers_reached)} pour la formule. Elle consiste à prendre les clients avec la fibre, sans engagement, dans leur première année, et sans aucune option de protection (sécurité en ligne, sauvegarde, assistance, appareil). "
         "L'ordre reste le même dans tous mes essais."),
        ("Les clients à appeler sont peu protégés.", f"{pct(no_sec)} n'ont ni assistance technique ni sécurité en ligne. Or les clients qui ont l'une des deux partent moins."),
    ],
    recommandations=[
        ("Chaque mois, refaire la liste et appeler les " + str(CALLS) + " premiers.", "Essayer avec eux un mois offert d'assistance technique ou de sécurité en ligne."),
        (f"Prendre {CALLS * 5 // 4} noms et en laisser {CALLS // 4}, tirés au hasard, sans appel.", "En comparant les départs des deux groupes pendant trois mois, on saura si les appels servent."),
        (f"Appeler les 250 suivants seulement si un appel, cadeau compris, coûte nettement moins de {num(cout['501 to 750'])} $.", "C'est ce qu'il ferait encaisser en moyenne, si l'on retenait pour un an un partant sur dix."),
    ],
    reserves=[
        "L'entreprise est imaginaire et les montants sont en dollars. Seule la méthode peut servir ailleurs.",
        "La formule dit qui risque de partir. Elle ne dit pas qui acceptera de rester.",
        "Avec des cartes prépayées, comme souvent en Afrique, un client part sans prévenir. Il faut d'abord fixer une règle, par exemple 90 jours sans recharge.",
    ],
    sources="Source : IBM, échantillon public Telco Customer Churn. Analyse, tableaux et code : github.com/Oladk/telco-churn-analysis",
)
print("Livrables écrits dans", OUT)
