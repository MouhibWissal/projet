"""
main.py — Démonstration VAEP
Match : FUS Rabat vs FAR Rabat
Données réelles : fus_FAR.csv (StatsBomb)
"""
import os
import pandas as pd

from joueur    import Joueur
from balle     import Balle
from action    import Action
from possession import Possession

# ═══════════════════════════════════════════════
# CHARGEMENT DU CSV
# ═══════════════════════════════════════════════
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fus_FAR.csv")
df  = pd.read_csv(CSV)

passes_df = df[df['event_type_name'] == 'Pass'].dropna(
    subset=['player_name', 'pass_recipient_name',
            'location_x', 'location_y',
            'end_location_x', 'end_location_y']
)

print("\n" + "="*55)
print("  SYSTÈME VAEP — FUS Rabat vs FAR Rabat")
print("="*55)
print(f"  CSV chargé : {len(df)} événements, {len(passes_df)} passes\n")

# ═══════════════════════════════════════════════
# JOUEURS (depuis CSV)
# ═══════════════════════════════════════════════

def creer_joueurs(equipe_nom):
    """Crée les joueurs d'une équipe depuis le CSV."""
    joueurs = {}
    rows = df[df['team_name'] == equipe_nom][
        ['player_name', 'player_position_name']
    ].dropna(subset=['player_name']).drop_duplicates('player_name')

    for _, r in rows.iterrows():
        nom   = r['player_name']
        poste = str(r.get('player_position_name', 'milieu'))
        joueurs[nom] = Joueur(nom, equipe_nom, poste)
    return joueurs

joueurs_fus = creer_joueurs("FUS Rabat")
joueurs_far = creer_joueurs("FAR Rabat")

print(f"  FUS Rabat : {len(joueurs_fus)} joueurs")
print(f"  FAR Rabat : {len(joueurs_far)} joueurs\n")

# ═══════════════════════════════════════════════
# BALLE
# ═══════════════════════════════════════════════
balle = Balle()

# ═══════════════════════════════════════════════
# FONCTION : construire une action depuis une possession CSV
# ═══════════════════════════════════════════════

def construire_action(poss_id, equipe_nom):
    """Construit un objet Action depuis une possession du CSV."""
    groupe = passes_df[
        (passes_df['possession']  == poss_id) &
        (passes_df['team_name']   == equipe_nom)
    ].reset_index(drop=True)

    action = Action(equipe_nom)
    for _, row in groupe.iterrows():
        action.ajouter_passe(
            float(row['location_x']),    float(row['location_y']),
            float(row['end_location_x']), float(row['end_location_y'])
        )
        # mettre à jour les stats du passeur
        passeur = row['player_name']
        jdict   = joueurs_fus if equipe_nom == "FUS Rabat" else joueurs_far
        if passeur in jdict:
            jdict[passeur].faire_passe()

    return action, groupe

# ═══════════════════════════════════════════════
# AFFICHAGE D'UNE ACTION
# ═══════════════════════════════════════════════

def afficher_action(num, action, groupe):
    print(f"  {'─'*50}")
    print(f"  ACTION {num} | {action.equipe} | {action.nb_passes} passes")
    print(f"  {'─'*50}")

    for _, row in groupe.iterrows():
        print(f"  ➤ {str(row['player_name'])[:22]:22} → {str(row['pass_recipient_name'])[:22]}")
        print(f"    ({row['location_x']:.0f},{row['location_y']:.0f})"
              f" → ({row['end_location_x']:.0f},{row['end_location_y']:.0f})")

    xf, yf = action._pos_finale()
    balle.deplacer(xf, yf)
    print(f"\n  {balle}")
    print(f"\n  XG  = {action.calculer_xg():.4f}  (probabilité de marquer)")
    print(f"  DXG = {action.calculer_dxg():.4f}  (danger défensif)")
    print(f"  XT  = {action.calculer_xt():.4f}  (menace offensive)")
    print(f"  DXT = {action.calculer_dxt():.4f}  (recul vers son but)")
    print(f"  {'─'*40}")

    for k in range(1, action.nb_passes + 1):
        pm = action.calculer_proba_marquer(k)
        pe = action.calculer_proba_encaisser(k)
        v  = action.calculer_vaep(k)
        print(f"  k={k} → P_marquer={pm:.4f}  P_encaisser={pe:.4f}  VAEP={v:+.4f}")

    v_final = action.calculer_vaep()
    print(f"\n  VAEP = {v_final:+.4f}  →  {'✅ Action offensive' if v_final >= 0 else '⚠️  Action risquée'}\n")

# ═══════════════════════════════════════════════
# SIMULATION : 4 actions réelles du match
# ═══════════════════════════════════════════════
#   Possession 6  : FUS, 3 passes, VAEP+, DXT=0
#   Possession 12 : FUS, 4 passes, VAEP+, DXT=0
#   Possession 11 : FAR, 3 passes, VAEP-, DXT>0
#   Possession 30 : FAR, 4 passes, VAEP-, DXT>0

scenarios = [
    (6,  "FUS Rabat"),
    (12, "FUS Rabat"),
    (11, "FAR Rabat"),
    (30, "FAR Rabat"),
]

poss_fus = Possession("FUS Rabat")
poss_far = Possession("FAR Rabat")

for num, (poss_id, equipe) in enumerate(scenarios, start=1):
    action, groupe = construire_action(poss_id, equipe)
    afficher_action(num, action, groupe)

    if equipe == "FUS Rabat":
        poss_fus.ajouter_action(action)
    else:
        poss_far.ajouter_action(action)

# ═══════════════════════════════════════════════
# BUTS RÉELS (depuis CSV)
# ═══════════════════════════════════════════════
print("="*55)
print("  BUTS RÉELS DU MATCH")
print("="*55)

score = {"FUS Rabat": 0, "FAR Rabat": 0}
buts  = df[(df['event_type_name'] == 'Shot') &
           (df['outcome_name']    == 'Goal')][
    ['player_name', 'team_name', 'minute', 'statsbomb_xg']
].drop_duplicates()

for _, but in buts.iterrows():
    score[but['team_name']] += 1
    jdict = joueurs_fus if but['team_name'] == "FUS Rabat" else joueurs_far
    if but['player_name'] in jdict:
        jdict[but['player_name']].marquer()
    print(f"  ⚽ {but['player_name']} ({but['team_name']})"
          f" | min {int(but['minute'])} | XG={but['statsbomb_xg']:.3f}")

print(f"\n  Résultat : FUS Rabat {score['FUS Rabat']} — {score['FAR Rabat']} FAR Rabat\n")

# ═══════════════════════════════════════════════
# RAPPORT FINAL
# ═══════════════════════════════════════════════
print("="*55)
print("  RAPPORT FINAL")
print("="*55)
print(f"\n  {poss_fus}")
print(f"  {poss_far}")

# ═══════════════════════════════════════════════
# STATISTIQUES JOUEURS (depuis CSV)
# ═══════════════════════════════════════════════
print("\n" + "="*55)
print("  STATISTIQUES JOUEURS (depuis CSV)")
print("="*55)

p_count = passes_df.groupby(['player_name','team_name']).size().reset_index(name='passes')
shots   = df[df['event_type_name']=='Shot'].dropna(subset=['player_name'])
xg_j    = shots.groupby(['player_name','team_name'])['statsbomb_xg'].sum().reset_index()
xg_j.columns = ['player_name','team_name','xg']
buts_j  = shots[shots['outcome_name']=='Goal'].groupby(
            ['player_name','team_name']).size().reset_index(name='buts')

stats = p_count.merge(xg_j, on=['player_name','team_name'], how='outer')
stats = stats.merge(buts_j, on=['player_name','team_name'], how='outer').fillna(0)
stats = stats.sort_values('passes', ascending=False)

print(f"\n  {'Joueur':28} | {'Equipe':9} | Passes | XG    | Buts")
print("  " + "─"*58)
for _, r in stats.head(10).iterrows():
    print(f"  {str(r['player_name']):28} | {str(r['team_name']):9} |"
          f"  {int(r['passes']):4}  | {r['xg']:.3f} |  {int(r['buts'])}")

# ═══════════════════════════════════════════════
# ANALYSE VAEP SELON k
# ═══════════════════════════════════════════════
print("\n" + "="*55)
print("  ANALYSE VAEP SELON k — Action 1 (FUS Rabat)")
print("="*55)

a1, _ = construire_action(6, "FUS Rabat")
print(f"\n  {'k':>3} | {'P_marquer':>10} | {'P_encaisser':>12} | {'VAEP':>8}")
print("  " + "─"*40)
for k in range(1, 6):
    print(f"  {k:>3} | {a1.calculer_proba_marquer(k):>10.4f} |"
          f" {a1.calculer_proba_encaisser(k):>12.4f} | {a1.calculer_vaep(k):>+8.4f}")

print()
