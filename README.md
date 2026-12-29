# KICAD-C2000-devkit

- **Devkits B and C share the same connector** — two 2 × 24 headers, a ground
  pin facing every signal; F28P551 and F28P550 are interchangeable on the
  [powershield](https://github.com/Nicolboy/KICAD-C2000-powershield)
- **Pinout as code** — the pin spec lives in Markdown; scripts derive the MCU
  symbols and devkit A from it and check GPIO/pin uniqueness
- Devkit B and C PCBs **routed 100% on 4 layers**, DRC clean
- **Devkit C is hand-assembly friendly** — every SMD part on the top side

Carrier boards for a TMS320 C2000 digital power-converter controller,
supervised by an ESP32-C6 for Wi-Fi and FOTA updates, designed in KiCad 10.

Shield d'isolation et cartes devkit pour TMS320 C2000, conçus sous KiCad 10.
Le brochage est décrit en Markdown ; les symboles MCU et le devkit A en sont
**générés**. Les devkits B et C, routés, s'éditent désormais à la main.

Cible : une commande numérique de convertisseur de puissance isolé, pilotée par
un C2000 et supervisée par un ESP32-C6 pour le Wi-Fi et la mise à jour FOTA.

<p align="center">
  <img src="doc/devkit_C_F28P550.png" alt="Rendu 3D de la carte Devkit TMS320F28P550-LQFP64" width="700px">
</p>

---

## Architecture — quatre cartes, une barrière

> Architecture d'origine. Le shield est désormais développé dans
> [`KICAD-C2000-powershield`](https://github.com/Nicolboy/KICAD-C2000-powershield) :
> il produit lui-même les rails isolés, et la carte de puissance décrite ici
> est remplacée par des cartes DC/DC enfichables.

| Carte | Rôle |
|---|---|
| **Puissance** | Conversion, barrière d'isolation, isolateurs (AMC0311S, AMC0300R, ISO7710, DPC817), shunts en connexion Kelvin, régulateurs |
| **Shield** | Support mécanique des deux devkits, adaptation de brochage, conditionnement analogique, protections. **Aucun composant isolé** |
| **Devkit C2000** | MCU, deux LDO 3,3 V, JTAG, bouton reset, LED, cavalier de boot |
| **Devkit ESP32** | Wi-Fi, hôte FOTA, écran OLED en SPI |

L'isolation est entièrement confinée à la carte de puissance. Le shield ne fait
que du conditionnement côté froid : c'est ce qui permet de le fabriquer en
2 couches à la maison sans se poser de question de ligne de fuite.

Liaison shield ↔ puissance : quatre nappes 2 × 8 à **alternance signal / masse
stricte 1:1**, aucune alimentation dedans. Le +5 V passe par un connecteur
séparé — les 500 mA de la commande n'ont pas à partager leur retour avec les
masses de référence des voies ADC.

---

## Les connecteurs

| Devkit | Connecteur | Compatible powershield |
|---|---|---|
| A (F280037) | deux rangées de 28 broches, entraxe 25,4 mm | non |
| B (F28P551) | deux embases 2 × 24, masse en vis-à-vis de chaque signal | oui |
| C (F28P550) | identique à B | oui |

À l'origine, A et B partageaient le même brochage sur 56 positions. Le bloc
logique CLB du F28P551, absent du F280037, a fait diverger les deux cartes
(décision #13), puis B est passé aux embases 2 × 24 pour redonner un retour de
masse à chaque signal ([`doc/connecteur-v2-plan.md`](doc/connecteur-v2-plan.md)).

---

## Le brochage est du code

Le fichier [`doc/spec-devkit.md`](doc/spec-devkit.md) fait autorité pour
l'attribution des broches. Les symboles MCU et le devkit A en découlent par
génération — on ne modifie jamais un symbole de `build/` à la main.

```
doc/spec-devkit.md            source de vérité, relue par un humain
        │
        ├── gen_symbole_mcu.py   → build/C2000_MCU_LQFP64.kicad_sym
        │                          (dimensionne le symbole depuis les noms)
        │
        └── gen_devkit.py        → devkit_A_F280037.*
              ▲                    kicad_gen.py — primitives communes
              │
            src/*.kicad_sch        schémas source des devkits, versionnés

devkit_B_* devkit_C_* shield.* édités à la main dans KiCad — pas générés
```

L'intérêt n'est pas le gain de temps, c'est que **les règles de conception
deviennent exécutables**. Les générateurs vérifient ce que le document promet :
unicité des broches et des GPIO, masse de part et d'autre des voies de mesure de
courant, présence des réserves. Une divergence entre l'intention et le schéma
est une erreur de script, pas un oubli qu'on découvre au routage.

`gen_symbole_mcu.py` dimensionne par exemple le corps du symbole à partir de la
longueur réelle du nom de broche le plus long, pour que les textes des quatre
faces ne se croisent jamais — plutôt qu'une taille choisie à l'œil qui casse au
premier nom un peu long.

Le schéma généré ne contient **aucun fil** : toute la connectivité passe par des
étiquettes globales posées sur le point de connexion de chaque broche. C'est ce
qui permet d'ajouter un composant par script sans rien router. Sur B et C, les
groupes fonctionnels ont ensuite été câblés par fils pour être plus lisibles.

---

## Concevoir avec un agent

Une part inhabituelle du travail est faite par un agent : lire les datasheets,
en extraire les contraintes, écrire la spécification, générer les symboles,
poser les composants et choisir les boîtiers. Le passage du devkit C sur une
seule face a aussi été placé et routé par script (`outils/`), puis repris à la
main dans KiCad.

[`doc/methode-kicad-claude.md`](doc/methode-kicad-claude.md) documente cette
façon de travailler : le partage des rôles, le déroulé d'une séance, et surtout
les pièges de format rencontrés — chacun avec sa signature, parce que KiCad
répond « échec du chargement » et rien de plus quand un fichier est malformé.

---

## Projets KiCad

Quatre, pas un de plus.

| Projet | Contenu |
|---|---|
| `shield.*` | Ancien shield, remplacé par [`KICAD-C2000-powershield`](https://github.com/Nicolboy/KICAD-C2000-powershield) |
| `devkit_A_F280037.*` | Devkit TMS320F280037CSPM |
| `devkit_B_F28P551.*` | Devkit TMS320F28P551SG5PM |
| `devkit_C_F28P550.*` | Devkit TMS320F28P550SJ9PM (NPU) : même schéma que devkit_B au MCU près, tous les CMS sur le dessus |

---

## Reproduire

KiCad 10 et Python 3.12 requis. `kicad-cli` doit être dans le `PATH`.

```bash
python gen_symbole_mcu.py -o build/     # symboles MCU
python gen_devkit.py --force            # devkit A seulement

kicad-cli sch erc --exit-code-violations <projet>.kicad_sch
kicad-cli pcb drc --exit-code-violations <projet>.kicad_pcb
```

`shield.*`, `devkit_B_*` et `devkit_C_*` n'apparaissent pas ici : ils sont édités
à la main et ne se régénèrent pas. Le devkit A est en revanche **jetable** — toute
retouche manuelle y est perdue au prochain `--force`. Ce qui doit survivre se
modifie dans `src/` ou dans le générateur.

Le projet prévoit **deux versions de fabrication** par carte : 2 couches gravées à
la maison — pistes 1 mm, vias 2 mm, perçage 0,8 mm — pour itérer vite sur la
mécanique, et 4 couches en fabrication externe, avec plan de masse continu sous
la zone analogique. Même schéma, même brochage, seul le PCB change.

---

## État d'avancement

Travail en cours, et le dire plutôt que de le masquer :

- **Devkit C (F28P550)** — **PCB routé à 100 %** sur 4 couches, ERC et DRC sans
  erreur ni avertissement. Tous les CMS sont sur le dessus : un seul pochoir,
  une seule refusion, et les deux embases à souder dessous. 24 composants à
  souder. Plan de pose interactif :
  [`doc/montage/plan-de-pose-devkit_C.html`](doc/montage/plan-de-pose-devkit_C.html)
  (à télécharger puis ouvrir dans un navigateur) ; contrôles faits et limites
  dans le [rapport](doc/montage/RAPPORT.md).
- **Devkit B (F28P551)** — **PCB routé à 100 %** sur 4 couches, composants sur
  les deux faces. DRC sans erreur ni avertissement ; un seul avertissement à
  l'ERC (symbole du MCU différent de sa copie en librairie).
- **Devkit A (F280037)** — PCB **peuplé** (27 empreintes) mais pas routé : 106
  liaisons restent à faire. Il garde l'ancien connecteur 2 × 28.
- **Shield** — développé dans
  [`KICAD-C2000-powershield`](https://github.com/Nicolboy/KICAD-C2000-powershield).
- Aucune version « montage à la main » n'a encore été fabriquée ni mesurée.

Les points laissés ouverts — caractéristiques de sortie des AMC, courant
d'entrée du REFIN, choix de VREFHI — sont listés en fin de
[`doc/decisions.md`](doc/decisions.md). Ils attendent une lecture de datasheet,
pas une estimation.

---

## Décisions à ne pas défaire

Certains choix ressemblent à des inefficacités sans en être. Les treize sont
documentés dans [`doc/decisions.md`](doc/decisions.md), chacun avec sa raison et
ce qui casse si on le défait — entre autres :

- Les **PWM3 et PWM4 restent en réserve et restent des PWM** : ce sont les deux
  seules paires complémentaires HRPWM avec temps mort matériel disponibles.
- Chaque shunt sort **deux fois**, `_MES` filtré et `_CMP` direct. Le chemin
  comparateur attaque le CMPSS sans filtre anti-repliement : pas de retard sur
  le déclenchement de la Trip Zone, et un défaut du filtre ne désarme pas la
  protection.
- Les **16 voies ADC sortent toutes** pour 9 nécessaires, les 5 libres étant
  câblées jusqu'aux réserves de nappe. Une voie ajoutée plus tard se raccorde
  sans retoucher une seule carte.

---

## Licence

[CERN-OHL-S v2](LICENSE) — CERN Open Hardware Licence, fortement réciproque.

Tu peux étudier, modifier, fabriquer et distribuer ce matériel. En contrepartie,
si tu distribues un produit fondé dessus, ou une version modifiée, tu dois
publier les sources correspondantes sous la même licence.

C'est la licence de référence du matériel libre, l'équivalent de la GPL côté
logiciel. Si tu préfères une réciprocité limitée à la carte elle-même, ou pas de
réciprocité du tout, les variantes CERN-OHL-W et CERN-OHL-P existent.
