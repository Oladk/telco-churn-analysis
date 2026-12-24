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
from livrables import NAVY, ORANGE, GREY, build_deck, build_memo, chart_png, num, pct  # noqa: E402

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
last_250 = lambda k: cap.loc[k, "share_leavers_last_250"]
# Jusqu'où les appels restent utiles : dernière tranche de 250 où plus d'un appel sur deux joint un partant
utile = cap[(cap.index > CALLS) & (cap.share_leavers_last_250 > 0.5)]
limite = int(utile.index.max())
tranche_min, tranche_max = utile.share_leavers_last_250.min(), utile.share_leavers_last_250.max()
LIMITE = f"{limite:,}".replace(",", "\u00a0")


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
         "subtitle": "Score de départ construit, testé sur des clients jamais vus, et comparé à la règle simple du diagnostic",
         "note": "Étude personnelle sur données publiques, réalisée comme une mission de conseil fictive. "
                 "Ronald Oladé Dossou-Kohi, décembre 2026."},
        {"type": "stats", "title": "Quatre chiffres résument le résultat",
         "stats": [
             {"value": num(model_500), "label": f"clients partants joints en {CALLS} appels avec le score, contre {num(rule_500)} avec la règle simple", "tone": "focus"},
             {"value": pct(t_model.share_leavers), "label": f"des 100 appels test joignent un partant (intervalle {pct(ic_model[0])} à {pct(ic_model[1])}), contre {pct(t_rule.share_leavers)} pour la règle", "tone": "focus"},
             {"value": f"+{num(gain.mean() * 100)} pts", "label": f"d'avance moyenne sur la règle, avec {wins} tours de comparaison gagnés sur {len(gain)}", "tone": "nuit"},
             {"value": num(predicted), "label": f"départs annoncés par le score pour les {CALLS} appels\u00a0; il y en a eu {num(model_500)}", "tone": "nuit"},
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
                     f"Au-delà de {CALLS} appels, les appels restent utiles jusqu'à environ {LIMITE} : chaque tranche de 250 "
                     f"joint encore plus d'un partant sur deux ({pct(tranche_min)} à {pct(tranche_max)})."],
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
                  [f"2. Si l'équipe le peut, aller jusqu'à environ {LIMITE} appels ; au-delà, moins d'un appel sur deux joint un partant", "Équipe CRM", "Mois suivant, si capacité", "Partants par tranche de 250 appels"],
                  ["3. Comparer chaque mois les départs annoncés aux départs réels, et ajouter au score les incidents réseau et les appels au support", "Équipe data", "Chaque mois", "Écart entre annoncés et réels"],
                  [f"4. Étendre la liste à {CALLS * 5 // 4} clients et en tirer 1 sur 5 au hasard comme témoins, sans appel : les {CALLS} appels sont gardés", "Équipe CRM, data", "Dès le 1er mois", "Écart de départs entre appelés et témoins"]],
         "fontSize": 11,
         "source": f"Classer par score fois facture joint {pct(by_rev.monthly_revenue_of_leavers_reached / by_risk.monthly_revenue_of_leavers_reached - 1, 1)} "
                   f"de revenu en plus, mais {num((by_risk.share_left - by_rev.share_left) * CALLS)} partants de moins sur {CALLS} appels."},
        {"type": "bullets", "title": "Limites de l'étude et prochaines étapes",
         "bullets": [
             {"text": "Limites", "bold": True},
             "Un score prévoit qui part, pas qui peut être retenu : certains clients partiront quoi qu'on leur dise.",
             "Entreprise fictive de Californie (échantillon IBM). IBM parle tantôt d'un mois, tantôt d'un trimestre : les taux comparent des groupes, ce ne sont pas des taux mensuels.",
             "En usage réel, le score se calcule sur les clients actifs. En prépayé, il n'y a pas de contrat à résilier : il faut d'abord définir le départ, par exemple 90 jours sans recharge.",
             "XGBoost et une régression bien réglée se valent (80,6 % et 81,8 % de partants parmi les appelés).",
             {"text": "Prochaines étapes", "bold": True},
             "Cas 3 (prévu) : concevoir un essai avec groupe témoin pour savoir si l'offre retient. Un seul mois ne suffira pas.",
             "Ajouter au score les incidents réseau et les appels au support, s'ils sont disponibles."],
         "source": SRC},
    ],
}
build_deck(spec, OUT / "Appels_de_retention_qui_appeler.pptx", "contenu_support_cas2.json")

# ------------------------------------------------------------------ note
fig, ax = plt.subplots(figsize=(4.2, 2.6))
k = np.r_[0, cap.index.to_numpy()]
ax.plot(k, np.r_[0, cap.leavers_reached], color=ORANGE, lw=2.2, label="Score")
ax.plot(k, k * y.mean(), color=NAVY, lw=2, label="Appels au hasard")
ax.axvline(CALLS, color=NAVY, lw=0.8, ls=":")
ax.text(CALLS + 40, cap.leavers_reached.max() * 0.97, f"{CALLS} appels", fontsize=7, color=NAVY)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.tick_params(labelsize=7.5)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", "\u00a0")))
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", "\u00a0")))
ax.set_xlabel("Nombre d'appels", fontsize=7.5)
ax.set_ylabel("Partants joints", fontsize=7.5)
ax.legend(frameon=False, fontsize=7.5, loc="lower right")
fig.tight_layout()

build_memo(
    OUT / "Note_appels_de_retention.pdf",
    title="Note : qui appeler en premier pour retenir les clients",
    topic="Rétention des clients", date="13 décembre 2026",
    to="Responsable de l'équipe CRM, opérateur télécom (mission fictive)",
    sender="Ronald Oladé Dossou-Kohi, analyste",
    subject="Score de départ : quels clients appeler chaque mois",
    bottom_line=(f"Chaque mois, appeler les {CALLS} clients actifs au score le plus élevé. Sur des clients jamais vus, "
                 f"<b class=\"o\">{pct(t_model.share_leavers)} des appels joignaient un partant</b>, contre "
                 f"{pct(t_rule.share_leavers)} avec la règle simple du diagnostic et {pct(t_rand.share_leavers)} au hasard."),
    findings=[
        ("Le score joint plus de partants que la règle, avec une marge nette mais modeste.",
         f"{num(model_500)} partants en {CALLS} appels, contre {num(rule_500)} pour la règle. Sur des clients jamais vus : "
         f"{num(t_model.leavers_reached)} sur 100 contre {num(t_rule.leavers_reached)}, un écart que ce test seul ne suffit pas à confirmer "
         f"(intervalles de {pct(ic_model[0])} à {pct(ic_model[1])} et de {pct(ic_rule[0])} à {pct(ic_rule[1])}) ; les {len(gain)} tours de comparaison le confirment : le score les gagne tous."),
        ("Les appels au-delà de 500 restent utiles", f"jusqu'à environ {LIMITE} : chaque tranche de 250 appels joint encore "
         f"plus d'un partant sur deux ({pct(tranche_min)} à {pct(tranche_max)})."),
        ("Le score dit ce qu'il annonce.", f"Pour les {CALLS} appels, il prévoyait {num(predicted)} départs ; il y en a eu "
         f"{num(model_500)}. L'équipe peut planifier sa charge à partir des scores."),
    ],
    chart=chart_png(fig),
    chart_caption="Partants joints selon le nombre d'appels, avec le score et au hasard.",
    recommendations=[
        ("Chaque mois :", f"calculer le score sur les clients actifs, appeler les {CALLS} premiers et offrir un mois d'assistance technique ou de sécurité en ligne : "
         f"{pct(no_sec)} n'en ont aucune, et ce sont les deux seules options qui vont avec le fait de rester."),
        ("Si l'équipe le peut :", f"aller jusqu'à environ {LIMITE} appels, et comparer chaque mois les départs annoncés aux départs réels."),
        ("Mesurer l'effet :", f"étendre la liste à {CALLS * 5 // 4} clients et en tirer 1 sur 5 au hasard, sans appel. C'est la seule façon de savoir si les appels retiennent."),
    ],
    base_and_limits=("Échantillon public IBM Telco : 7 043 clients, une photographie d'une entreprise fictive de Californie. Modèle choisi sur 80 % des "
                     "clients et jugé une fois sur les 20 % restants. Un score prévoit qui part, pas qui peut être retenu. Parmi les appelés, "
                     "partants et non partants se ressemblent : des données d'usage et d'incidents amélioreraient le score. "
                     f"Dans cet échantillon, la liste sert à vérifier le score : {num(deja_partis)} des {CALLS} sont déjà partis. "
                     "Analyse et code : github.com/Oladk/telco-churn-analysis."),
)
print("Livrables écrits dans", OUT)
