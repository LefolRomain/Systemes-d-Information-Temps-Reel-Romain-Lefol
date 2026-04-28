import subprocess
import os
import time
from pathlib import Path
import matplotlib.pyplot as plt


# Avant de lancer le projet Python, veuillez compiler le fichier Tau1.c.
#
# Sous Windows :
# gcc Tau1.c -O2 -o Tau1.exe
#
# Sous Linux / macOS :
# gcc Tau1.c -O2 -o Tau1
#
# L'executable doit être dans le même dossier que ce script Python.

DOSSIER_PROJET = Path(__file__).resolve().parent

if os.name == "nt":
    EXECUTABLE_C = DOSSIER_PROJET / "Tau1.exe"
else:
    EXECUTABLE_C = DOSSIER_PROJET / "Tau1"



# Nombre de mesures
runs = 100
mesures = []

# Mesure des temps d'exécution de Tau1.exe
for i in range(runs):
    debut = time.perf_counter()

    subprocess.run([str(EXECUTABLE_C)], check=True)

    fin = time.perf_counter()

    temps_execution = fin - debut
    mesures.append(temps_execution)

    print(f"Run {i + 1} : {temps_execution:.3f} s")

# Tri des valeurs pour calculer les quartiles
mesures.sort()

# Nombre de mesures
n = len(mesures)

# Calcul des statistiques
mini = mesures[0]
q1 = mesures[n // 4]
mediane = mesures[n // 2]
q3 = mesures[(3 * n) // 4]
maxi = mesures[-1]

# WCET choisi pour C1
WCET_C1 = maxi

# Affichage
print("Min =", mini, "s")
print("Q1 =", q1, "s")
print("Q2 =", mediane, "s")
print("Q3 =", q3, "s")
print("Max =", maxi, "s")
print("WCET_C1 =", WCET_C1, "s")



# Calcul du facteur d'utilisation total du système
utilisation = (WCET_C1 / 10) + (3 / 10) + (2 / 20) + (2 / 20) + (2 / 40) + (2 / 40) + (3 / 80)

print("Utilisation totale =", utilisation)

# Vérification de la condition nécessaire de schedulabilité
if utilisation > 1:
    print("Utilisation > 1 : le systeme n'est pas schedulable")
else:
    print("Utilisation <= 1 : le systeme peut etre schedulable")

# Définition de l'hyperpériode du système
hyperperiode = 80
print("Hyperperiode =", hyperperiode, "s")

# Ordre de référence des tâches dans le tableau de l'énoncé
ordre_tableau = {
    "tau1": 1,
    "tau2": 2,
    "tau3": 3,
    "tau4": 4,
    "tau5": 5,
    "tau6": 6,
    "tau7": 7
}

# Génération de l'ensemble des jobs sur une hyperpériode
jobs = []

# Génération des jobs de période 10 s
for t in range(0, hyperperiode, 10):
    jobs.append({
        "nom": "tau1",
        "arrivee": t,
        "deadline": t + 10,
        "execution": WCET_C1,
        "ordre": ordre_tableau["tau1"]
    })
    jobs.append({
        "nom": "tau2",
        "arrivee": t,
        "deadline": t + 10,
        "execution": 3,
        "ordre": ordre_tableau["tau2"]
    })

# Génération des jobs de période 20 s
for t in range(0, hyperperiode, 20):
    jobs.append({
        "nom": "tau3",
        "arrivee": t,
        "deadline": t + 20,
        "execution": 2,
        "ordre": ordre_tableau["tau3"]
    })
    jobs.append({
        "nom": "tau4",
        "arrivee": t,
        "deadline": t + 20,
        "execution": 2,
        "ordre": ordre_tableau["tau4"]
    })

# Génération des jobs de période 40 s
for t in range(0, hyperperiode, 40):
    jobs.append({
        "nom": "tau5",
        "arrivee": t,
        "deadline": t + 40,
        "execution": 2,
        "ordre": ordre_tableau["tau5"]
    })
    jobs.append({
        "nom": "tau6",
        "arrivee": t,
        "deadline": t + 40,
        "execution": 2,
        "ordre": ordre_tableau["tau6"]
    })

# Génération du job de période 80 s
for t in range(0, hyperperiode, 80):
    jobs.append({
        "nom": "tau7",
        "arrivee": t,
        "deadline": t + 80,
        "execution": 3,
        "ordre": ordre_tableau["tau7"]
    })

print("Nombre total de jobs =", len(jobs))

# -----------------------------
# Ordonnancement EDF non préemptif
# -----------------------------

planning_final = []
jobs_restants = jobs.copy()
temps_courant = 0
waiting_total = 0

while len(jobs_restants) > 0:

    # Sélection des jobs déjà libérés à l'instant courant
    jobs_disponibles = []

    for job in jobs_restants:
        if job["arrivee"] <= temps_courant:
            jobs_disponibles.append(job)

    # Si aucun job n'est disponible, l'horloge avance jusqu'à la prochaine arrivée
    if len(jobs_disponibles) == 0:
        temps_courant = min(job["arrivee"] for job in jobs_restants)
        continue

    # Sélection du job selon la politique EDF
    # En cas d'égalité de deadline, l'ordre du tableau est utilisé comme critère secondaire
    job_selectionne = min(
        jobs_disponibles,
        key=lambda x: (
            x["deadline"],
            x["ordre"]
        )
    )

    # Calcul des indicateurs temporels du job sélectionné
    temps_debut = temps_courant
    temps_fin = temps_debut + job_selectionne["execution"]
    temps_attente = temps_debut - job_selectionne["arrivee"]
    temps_reponse = temps_fin - job_selectionne["arrivee"]

    # Vérification du respect de la deadline
    if temps_fin <= job_selectionne["deadline"]:
        deadline_respectee = True
    else:
        deadline_respectee = False

    # Ajout du job ordonnancé au planning final
    planning_final.append({
        "nom": job_selectionne["nom"],
        "arrivee": job_selectionne["arrivee"],
        "deadline": job_selectionne["deadline"],
        "execution": job_selectionne["execution"],
        "debut": temps_debut,
        "fin": temps_fin,
        "attente": temps_attente,
        "response_time": temps_reponse,
        "deadline_ok": deadline_respectee
    })

    # Mise à jour des variables globales
    waiting_total = waiting_total + temps_attente
    temps_courant = temps_fin
    jobs_restants.remove(job_selectionne)

print("\nPlanning final :")

for ligne in planning_final:
    print(
        ligne["nom"],
        "| arrivee =", ligne["arrivee"],
        "| deadline =", ligne["deadline"],
        "| execution =", ligne["execution"],
        "| debut =", ligne["debut"],
        "| fin =", ligne["fin"],
        "| attente =", ligne["attente"],
        "| response time =", ligne["response_time"],
        "| deadline OK =", ligne["deadline_ok"]
    )

print("\nWaiting total =", waiting_total, "s")

# Vérification globale du respect des deadlines
toutes_deadlines_respectees = True

for ligne in planning_final:
    if ligne["deadline_ok"] == False:
        toutes_deadlines_respectees = False

if toutes_deadlines_respectees:
    print("Aucune deadline manquee")
else:
    print("Il y a au moins une deadline manquee")

# -----------------------------
## Ordonnancement non préemptif inspiré de SJF
# -----------------------------
# Cette stratégie vise à réduire le temps d'attente total.
# À chaque étape, chaque job disponible est testé comme prochain choix possible.
# Un choix est conservé seulement s'il ne provoque pas de dépassement de deadline
# pour une tâche autre que tau5.
# Parmi les choix valides, on retient ensuite celui qui est le plus favorable
# au temps d'attente total.


SJF_planning_final = []
SJF_jobs_restants = jobs.copy()
SJF_temps_courant = 0
SJF_waiting_total = 0

while len(SJF_jobs_restants) > 0:

    # On construit la liste des jobs déjà arrivés au temps courant
    SJF_jobs_disponibles = []

    for SJF_job in SJF_jobs_restants:
        if SJF_job["arrivee"] <= SJF_temps_courant:
            SJF_jobs_disponibles.append(SJF_job)

    # Si aucun job n'est encore disponible,
    # on avance directement jusqu'à la prochaine arrivée
    if len(SJF_jobs_disponibles) == 0:
        SJF_temps_courant = min(SJF_job["arrivee"] for SJF_job in SJF_jobs_restants)
        continue

    # Vérification rapide :
    # si une tâche autre que tau5 ne peut déjà plus respecter sa deadline
    # même en étant lancée immédiatement, alors le planning devient impossible
    for SJF_job in SJF_jobs_disponibles:
        if SJF_job["nom"] != "tau5":
            SJF_fin_immediate = SJF_temps_courant + SJF_job["execution"]

            if SJF_fin_immediate > SJF_job["deadline"]:
                raise RuntimeError(
                    "Planning SJF impossible : "
                    + SJF_job["nom"]
                    + " ne peut plus respecter sa deadline."
                )

    # On va stocker ici les choix jugés valides
    SJF_choix_valides = []

    # Chaque job disponible est testé comme prochain job possible
    for SJF_job_teste in SJF_jobs_disponibles:

        # Date de fin du job testé s'il est exécuté tout de suite
        SJF_fin_job_teste = SJF_temps_courant + SJF_job_teste["execution"]

        # Si le job testé dépasse déjà sa propre deadline
        # et que ce n'est pas tau5, alors le planning est impossible
        if SJF_job_teste["nom"] != "tau5" and SJF_fin_job_teste > SJF_job_teste["deadline"]:
            raise RuntimeError(
                "Planning SJF impossible : "
                + SJF_job_teste["nom"]
                + " depasse sa deadline."
            )

        # On construit la liste des autres jobs déjà disponibles
        # tau5 n'est pas incluse dans ce test car c'est la seule tâche
        # qu'on autorise éventuellement à dépasser sa deadline
        SJF_autres_jobs = []

        for SJF_job in SJF_jobs_disponibles:
            if SJF_job != SJF_job_teste and SJF_job["nom"] != "tau5":
                SJF_autres_jobs.append(SJF_job)

        # Les autres jobs sont rangés selon EDF
        # Ici, EDF ne sert pas à faire tout l'ordonnancement :
        # il sert seulement à tester si le choix courant reste sûr
        # pour les autres tâches critiques
        SJF_autres_jobs = sorted(
            SJF_autres_jobs,
            key=lambda SJF_x: (
                SJF_x["deadline"],
                SJF_x["ordre"]
            )
        )

        # Le temps de test commence à la fin du job qu'on est en train de tester
        SJF_temps_test = SJF_fin_job_teste
        SJF_choix_est_valide = True

        # On simule ensuite les autres jobs critiques
        # pour voir si le choix testé met une autre tâche en retard
        for SJF_job in SJF_autres_jobs:
            SJF_temps_test = SJF_temps_test + SJF_job["execution"]

            if SJF_temps_test > SJF_job["deadline"]:
                SJF_choix_est_valide = False
                break

        # Si aucune deadline critique n'est cassée,
        # alors le choix est conservé
        if SJF_choix_est_valide:
            SJF_choix_valides.append(SJF_job_teste)

    # Si aucun choix valide n'existe,
    # alors on considère que le planning est impossible
    if len(SJF_choix_valides) == 0:
        raise RuntimeError(
            "Planning SJF impossible : aucun choix valide ne permet de respecter les deadlines critiques."
        )

    # Parmi les choix valides, on applique une logique inspirée de SJF :
    # 1) tau5 passe après les autres si possible
    # 2) on prend le plus petit temps d'exécution
    # 3) puis la deadline la plus proche
    # 4) puis l'ordre du tableau
    SJF_job_selectionne = min(
        SJF_choix_valides,
        key=lambda SJF_x: (
            SJF_x["nom"] == "tau5",
            SJF_x["execution"],
            SJF_x["deadline"],
            SJF_x["ordre"]
        )
    )

    # Calcul des différents temps pour le job sélectionné
    SJF_temps_debut = SJF_temps_courant
    SJF_temps_fin = SJF_temps_debut + SJF_job_selectionne["execution"]
    SJF_temps_attente = SJF_temps_debut - SJF_job_selectionne["arrivee"]
    SJF_temps_reponse = SJF_temps_fin - SJF_job_selectionne["arrivee"]

    # Vérification du respect de la deadline du job choisi
    if SJF_temps_fin <= SJF_job_selectionne["deadline"]:
        SJF_deadline_respectee = True
    else:
        SJF_deadline_respectee = False

    # Sécurité supplémentaire
    # si une tâche autre que tau5 rate sa deadline,
    # on arrête immédiatement le programme
    if SJF_deadline_respectee == False and SJF_job_selectionne["nom"] != "tau5":
        raise RuntimeError(
            "Planning SJF impossible : "
            + SJF_job_selectionne["nom"]
            + " rate sa deadline."
        )

    # Ajout du job choisi dans le planning final
    SJF_planning_final.append({
        "nom": SJF_job_selectionne["nom"],
        "arrivee": SJF_job_selectionne["arrivee"],
        "deadline": SJF_job_selectionne["deadline"],
        "execution": SJF_job_selectionne["execution"],
        "debut": SJF_temps_debut,
        "fin": SJF_temps_fin,
        "attente": SJF_temps_attente,
        "response_time": SJF_temps_reponse,
        "deadline_ok": SJF_deadline_respectee
    })

    # Mise à jour après exécution du job choisi
    SJF_waiting_total = SJF_waiting_total + SJF_temps_attente
    SJF_temps_courant = SJF_temps_fin
    SJF_jobs_restants.remove(SJF_job_selectionne)

print("\nPlanning final SJF :")

for SJF_ligne in SJF_planning_final:
    print(
        SJF_ligne["nom"],
        "| arrivee =", SJF_ligne["arrivee"],
        "| deadline =", SJF_ligne["deadline"],
        "| execution =", SJF_ligne["execution"],
        "| debut =", SJF_ligne["debut"],
        "| fin =", SJF_ligne["fin"],
        "| attente =", SJF_ligne["attente"],
        "| response time =", SJF_ligne["response_time"],
        "| deadline OK =", SJF_ligne["deadline_ok"]
    )

print("\nSJF_waiting_total =", SJF_waiting_total, "s")

# on regarde si toutes les tâches autres que tau5 respectent leur deadline
SJF_toutes_deadlines_critiques_respectees = True

for SJF_ligne in SJF_planning_final:
    if SJF_ligne["deadline_ok"] == False and SJF_ligne["nom"] != "tau5":
        SJF_toutes_deadlines_critiques_respectees = False

if SJF_toutes_deadlines_critiques_respectees:
    print("Aucune deadline manquee pour les taches autres que tau5")
else:
    print("Il y a au moins une deadline manquee sur une tache autre que tau5")

# Comptage du nombre de deadlines manquées par tau5
SJF_tau5_deadlines_manquees = 0

for SJF_ligne in SJF_planning_final:
    if SJF_ligne["deadline_ok"] == False and SJF_ligne["nom"] == "tau5":
        SJF_tau5_deadlines_manquees = SJF_tau5_deadlines_manquees + 1

print("Nombre de deadlines manquees par tau5 =", SJF_tau5_deadlines_manquees)

def plot_planning(planning, hyperperiode, titre="Planning non preemptif"):
    fig, ax = plt.subplots(figsize=(12, 6))

    couleurs = {
        "tau1": "tab:red",
        "tau2": "tab:orange",
        "tau3": "tab:blue",
        "tau4": "tab:purple",
        "tau5": "tab:green",
        "tau6": "tab:cyan",
        "tau7": "tab:pink"
    }

    for job in planning:
        nom = job["nom"]
        debut = job["debut"]
        duree = job["execution"]
        deadline = job["deadline"]
        deadline_ok = job["deadline_ok"]

        y_pos = int(nom[-1])   # ex: "tau3" -> 3

        ax.broken_barh(
            [(debut, duree)],
            (y_pos - 0.4, 0.8),
            facecolors=couleurs[nom],
            edgecolor="black",
            alpha=0.8
        )

        ax.text(
            debut + duree / 2,
            y_pos,
            nom,
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
            fontsize=9
        )

        if not deadline_ok:
            ax.plot(deadline, y_pos, "rx", markersize=10, markeredgewidth=2)

    ax.set_ylim(0.5, 7.5)
    ax.set_xlim(0, hyperperiode)
    ax.set_xlabel("Temps (s)")
    ax.set_ylabel("Taches")
    ax.set_yticks(range(1, 8))
    ax.set_yticklabels([f"tau{i}" for i in range(1, 8)])
    ax.set_title(titre)
    ax.grid(True, axis="x", linestyle="--", alpha=0.6)

    plt.tight_layout()
    plt.show()
    
plot_planning(planning_final, hyperperiode, "Planning EDF non preemptif")
plot_planning(SJF_planning_final, hyperperiode, "Planning SJF non preemptif")

    

# -----------------------------
# Affichage de l'histogramme des mesures de tau1
# -----------------------------

# Histogramme des temps mesurés
plt.hist(mesures, bins=10, edgecolor="black")

# Affichage des quartiles sur le graphique
plt.axvline(q1, color="red", linestyle="--", label="Q1")
plt.axvline(mediane, color="red", linestyle="--", label="Q2")
plt.axvline(q3, color="red", linestyle="--", label="Q3")

plt.xlabel("Temps d'exécution (s)")
plt.ylabel("Nombre de mesures")
plt.title("Répartition des temps d'exécution de tau1")
plt.legend()
plt.show()
