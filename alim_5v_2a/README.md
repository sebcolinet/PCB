# Alimentation 5V / 2A stabilisée — 230V AC

Projet KiCad : schéma + PCB 100 × 70 mm + rendu PNG de la face dessus.

⚠️ **DANGER : ce circuit est relié directement au secteur 230V.** Ne jamais toucher
le PCB sous tension. Prévoir un boîtier isolant, un fusible, et faire valider le
design par une personne expérimentée avant fabrication.

## Principe
230V → fusible 315 mA temporisé → varistance S14K275 → transfo 230V/9V~ 36 VA
→ pont de diodes 4 A → filtrage 4700 µF → **7805** → 5V stabilisé (2 A).

## Fichiers
- `alim_5v_2a.kicad_sch` — schéma (KiCad 7/8)
- `alim_5v_2a.kicad_pcb` — PCB, routage simple face (F.Cu) + quelques pistes B.Cu
- `pcb_top.png` — rendu de la face dessus (F.Cu ; pistes B.Cu en rouge foncé)
- `bom.csv` — nomenclature

## Nomenclature (bom.csv)
| Réf | Composant | Remarque |
|-----|-----------|----------|
| J1 | Bornier 2 pôles 5,08 mm | Entrée 230V (L/N) |
| F1 | Fusible 315 mA temporisé 5×20 + porte-fusible | Obligatoire |
| RV1 | Varistance S14K275 (275 V~) | Protection surtensions |
| TR1 | Transfo 230V / 9V~ ≥ 36 VA (4 A) | Isolation renforcée primaire/secondaire |
| BR1 | Pont de diodes 4 A type GBU/KBU ≥ 400 V | |
| C1 | 4700 µF / 25 V radial D16 | Filtrage |
| C2 | 100 nF / 63 V céramique | HF entrée régulateur |
| U1 | 7805 (TO-220) | **Radiateur obligatoire** (~11 W dissipés à 2 A, viser ≤ 5 °C/W) |
| C3 | 220 µF / 16 V | Filtrage sortie |
| C4 | 100 nF / 63 V | HF sortie |
| R1 | 1 kΩ 1/4 W | |
| D1 | LED 3 mm rouge | Témoin 5V |
| J2 | Bornier 2 pôles 5,08 mm | Sortie 5V / 2A |
| H1–H4 | Trous de montage M3 | |

## Règles de sécurité intégrées au PCB
- Creepage/clearance ≥ 6 mm entre cuivre primaire (230V) et secondaire/5V.
- Zone secteur confinée en haut de la carte, séparée de la partie basse tension.
- Pistes secteur en 2,5 mm ; plan de masse/GND en 2,5 mm côté basse tension.

## Limites connues
- Rendement médiocre (~45 %) : le 7805 dissipe ~11 W à 2 A → **radiateur
  conséquent indispensable**, sinon le régulateur se met en protection thermique.
- Pour un usage permanent à 2 A, préférer un module buck (à découpage) après le
  pont, ou une alim à découpage intégrée.

## Utilisation dans KiCad
1. Ouvrir `alim_5v_2a.kicad_sch` puis `alim_5v_2a.kicad_pcb` (KiCad 7 ou 8).
2. Pour la fabrication : Fichier → Tracer → Gerber, ou `pcbnew` en ligne de commande.
