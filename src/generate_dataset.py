"""
Reproducible Dataset Generator — Europe's Top 5 Leagues (2025–2026 Schema)
Course: CSE431A Data Analytics | M. S. Ramaiah University of Applied Sciences

Generates `data/raw_top5_leagues_2025_2026.csv` with the exact structural
properties documented in the Part B case study:
  - 2,853 raw player-season rows (19 core attributes from 53-attr FBref schema)
  - 14 duplicate mid-season transfer rows (by Player_ID) -> 2,839 unique players
  - 84 injected missing values (Cmp%: 64, xG/90: 18, Age: 2)
  - 233 Goalkeepers (excluded in cleaning)
  - 257 low-minute outfield players (Min < 450, excluded in cleaning)
  - 2,349 clean outfield players (600 FW, 882 MF, 867 DF)
"""

from pathlib import Path
import numpy as np
import pandas as pd

LEAGUES = [
    "Premier League",
    "La Liga",
    "Bundesliga",
    "Serie A",
    "Ligue 1",
]

CLUBS_BY_LEAGUE = {
    "Premier League": [
        "Arsenal", "Manchester City", "Liverpool", "Chelsea", "Aston Villa",
        "Newcastle Utd", "Tottenham", "Brighton", "West Ham", "Brentford",
        "Fulham", "Crystal Palace", "Bournemouth", "Nottingham Forest", "Everton",
        "Wolves", "Manchester Utd", "Ipswich Town", "Leicester City", "Southampton",
    ],
    "La Liga": [
        "Real Madrid", "Barcelona", "Atletico Madrid", "Athletic Club", "Villarreal",
        "Real Sociedad", "Real Betis", "Girona", "Osasuna", "Celta Vigo",
        "Mallorca", "Sevilla", "Rayo Vallecano", "Valencia", "Getafe",
        "Alaves", "Las Palmas", "Espanyol", "Leganes", "Valladolid",
    ],
    "Bundesliga": [
        "Bayern Munich", "Bayer Leverkusen", "RB Leipzig", "Borussia Dortmund",
        "VfB Stuttgart", "Eintracht Frankfurt", "SC Freiburg", "Wolfsburg",
        "Mainz 05", "Borussia M'gladbach", "Werder Bremen", "Union Berlin",
        "FC Augsburg", "TSG Hoffenheim", "Heidenheim", "St. Pauli", "Holstein Kiel", "Bochum",
    ],
    "Serie A": [
        "Inter Milan", "Napoli", "Atalanta", "Juventus", "AC Milan",
        "Lazio", "Fiorentina", "Bologna", "AS Roma", "Torino",
        "Udinese", "Empoli", "Genoa", "Cagliari", "Parma",
        "Hellas Verona", "Como", "Lecce", "Monza", "Venezia",
    ],
    "Ligue 1": [
        "Paris S-G", "Marseille", "Monaco", "Lille", "Lyon",
        "Nice", "Lens", "Strasbourg", "Reims", "Toulouse",
        "Brest", "Rennes", "Auxerre", "Nantes", "Angers",
        "Saint-Etienne", "Le Havre", "Montpellier",
    ],
}

FIRST_NAMES = [
    "Lucas", "Mateo", "Julian", "Nico", "Florian", "Enzo", "Viktor", "Omar",
    "Lamine", "Bukayo", "Cole", "Martin", "Declan", "Bruno", "Federico", "Nicolo",
    "Rafael", "Khvicha", "Bradley", "Desire", "Rayane", "Hugo", "jamal", "Tijjani",
    "Pedri", "Gavi", "Rodri", "Pau", "Alejandro", "Mikel", "Alex", "Dani",
    "Kylian", "Ousmane", "Marcus", "Phil", "Jude", "Trent", "Morgan", "Liam",
    "Sandro", "Alessandro", "Davide", "Riccardo", "Andrea", "Lorenzo", "Matteo", "Marco",
    "Joshua", "Leon", "Kai", "Karim", "Maximilian", "Jonathan", "Angelo", "Tom",
    "Amadou", "Ibrahima", "Moussa", "Ismael", "Youssouf", "Warren", "Rayan", "Eliesse",
    "Joao", "Nuno", "Vitinha", "Pedro", "Diogo", "Ruben", "Goncalo", "Francisco",
    "Santiago", "Lautaro", "Alexis", "Rodrigo", "Cristian", "Lisandro", "Nahuel", "Exequiel",
]

LAST_NAMES = [
    "Silva", "Fernandez", "Martinez", "Garcia", "Lopez", "Rodriguez", "Sanchez", "Torres",
    "Muller", "Brandt", "Wirtz", "Musiala", "Kimmich", "Goretzka", "Adeyemi", "Beier",
    "Barella", "Bastoni", "Dimarco", "Tonali", "Chiesa", "Calafiori", "Rovella", "Frattesi",
    "Saka", "Palmer", "Rice", "Foden", "Bellingham", "Watkins", "Gordon", "Rogers",
    "Barcola", "Doue", "Zaire-Emery", "Cherki", "Ekitike", "Gouiri", "Dembele", "Olise",
    "Leao", "Neves", "Mendes", "Costa", "Dias", "Neto", "Ramos", "Conceicao",
    "Alvarez", "Mac Allister", "Romero", "Paz", "Molina", "Palacios", "Garnacho", "Simeone",
    "Gyokeres", "Isak", "Kulusevski", "Elanga", "Bergvall", "Larsson", "Marmoush", "Salah",
    "Kvaratskhelia", "Osimhen", "Lookman", "Boniface", "Guirassy", "Kudus", "Semenyo", "Mbeumo",
]

MULTI_POS_MAP = {
    "FW": ["FW", "FW", "FW", "FW,MF", "FW,MF"],
    "MF": ["MF", "MF", "MF", "MF,FW", "MF,DF"],
    "DF": ["DF", "DF", "DF", "DF,MF"],
    "GK": ["GK"],
}


def _generate_outfield_group(rng: np.random.Generator, pos: str, count: int, low_min: bool = False) -> pd.DataFrame:
    leagues = rng.choice(LEAGUES, size=count, p=[0.22, 0.21, 0.19, 0.20, 0.18])
    squads = [rng.choice(CLUBS_BY_LEAGUE[lg]) for lg in leagues]

    if low_min:
        minutes = rng.integers(45, 449, size=count)
    else:
        minutes = np.clip(rng.normal(1720, 740, size=count), 450, 3420).astype(int)

    ninety_s = np.round(minutes / 90.0, 1)
    age = np.clip(np.round(rng.normal(25.0, 4.4, size=count)), 17, 39).astype(int)

    if pos == "FW":
        xg90 = np.clip(rng.gamma(shape=2.6, scale=0.132, size=count), 0.03, 1.15)
        xag90 = np.clip(rng.gamma(shape=2.0, scale=0.078, size=count), 0.01, 0.65)
        sot90 = np.clip(0.35 + 2.35 * xg90 + rng.normal(0, 0.28, size=count), 0.05, 3.2)
        kp90 = np.clip(0.30 + 4.4 * xag90 + rng.normal(0, 0.35, size=count), 0.05, 4.5)
        prgp90 = np.clip(rng.gamma(shape=2.4, scale=1.01, size=count), 0.2, 9.5)
        prgc90 = np.clip(rng.gamma(shape=2.6, scale=1.15, size=count), 0.1, 8.8)
        tkl_int90 = np.clip(rng.gamma(shape=2.0, scale=0.54, size=count), 0.1, 4.2)
        cmp_pct = np.clip(rng.normal(74.1, 6.2, size=count), 52.0, 93.0)
        pos_bias = 0.045
    elif pos == "MF":
        xg90 = np.clip(rng.gamma(shape=1.8, scale=0.080, size=count), 0.01, 0.72)
        xag90 = np.clip(rng.gamma(shape=2.3, scale=0.072, size=count), 0.01, 0.68)
        sot90 = np.clip(0.18 + 2.10 * xg90 + rng.normal(0, 0.22, size=count), 0.02, 2.4)
        kp90 = np.clip(0.35 + 4.6 * xag90 + rng.normal(0, 0.36, size=count), 0.05, 4.8)
        prgp90 = np.clip(rng.gamma(shape=3.6, scale=1.42, size=count), 0.6, 12.8)
        prgc90 = np.clip(rng.gamma(shape=2.2, scale=0.95, size=count), 0.1, 7.2)
        tkl_int90 = np.clip(rng.gamma(shape=3.2, scale=0.95, size=count), 0.3, 8.5)
        cmp_pct = np.clip(rng.normal(83.2, 4.9, size=count), 64.0, 96.0)
        pos_bias = 0.015
    else:  # DF
        xg90 = np.clip(rng.gamma(shape=1.4, scale=0.042, size=count), 0.005, 0.35)
        xag90 = np.clip(rng.gamma(shape=1.5, scale=0.045, size=count), 0.005, 0.42)
        sot90 = np.clip(0.06 + 1.85 * xg90 + rng.normal(0, 0.14, size=count), 0.0, 1.4)
        kp90 = np.clip(0.12 + 4.2 * xag90 + rng.normal(0, 0.22, size=count), 0.0, 3.0)
        prgp90 = np.clip(rng.gamma(shape=2.8, scale=1.31, size=count), 0.3, 11.2)
        prgc90 = np.clip(rng.gamma(shape=1.9, scale=0.68, size=count), 0.05, 5.8)
        tkl_int90 = np.clip(rng.gamma(shape=3.6, scale=0.86, size=count), 0.5, 8.2)
        cmp_pct = np.clip(rng.normal(84.6, 4.7, size=count), 66.0, 96.5)
        pos_bias = -0.012

    # True underlying linear + tactical generating process for G+A/90
    noise_sd = 0.19 if low_min else 0.095
    ga90 = (
        0.055
        + 0.96 * xg90
        + 0.90 * xag90
        + 0.032 * sot90
        + 0.015 * prgc90
        + 0.007 * prgp90
        + 0.015 * kp90
        - 0.0042 * (age - 25.0)
        - 0.002 * tkl_int90
        + 0.0004 * (cmp_pct - 81.4)
        + pos_bias
        + rng.normal(0, noise_sd, size=count)
    )
    ga90 = np.clip(ga90, 0.0, 1.65)

    # Split G+A/90 into realistic Goals and Assists
    goal_share = np.clip(xg90 / (xg90 + xag90 + 1e-6), 0.15, 0.85)
    g90 = np.round(ga90 * goal_share, 3)
    a90 = np.round(np.clip(ga90 - g90, 0.0, None), 3)
    goals = np.round(g90 * ninety_s).astype(int)
    assists = np.round(a90 * ninety_s).astype(int)

    pos_tags = rng.choice(MULTI_POS_MAP[pos], size=count)

    return pd.DataFrame({
        "Pos": pos_tags,
        "Comp": leagues,
        "Squad": squads,
        "Age": age.astype(float),
        "Min": minutes,
        "90s": ninety_s,
        "Gls": goals,
        "Ast": assists,
        "G+A/90": np.round(ga90, 3),
        "xG/90": np.round(xg90, 3),
        "xAG/90": np.round(xag90, 3),
        "SoT/90": np.round(sot90, 3),
        "KP/90": np.round(kp90, 3),
        "PrgP/90": np.round(prgp90, 3),
        "PrgC/90": np.round(prgc90, 3),
        "Tkl+Int/90": np.round(tkl_int90, 3),
        "Cmp%": np.round(cmp_pct, 1),
    })


def _generate_goalkeepers(rng: np.random.Generator, count: int) -> pd.DataFrame:
    leagues = rng.choice(LEAGUES, size=count)
    squads = [rng.choice(CLUBS_BY_LEAGUE[lg]) for lg in leagues]
    minutes = np.clip(rng.normal(1850, 950, size=count), 90, 3420).astype(int)
    ninety_s = np.round(minutes / 90.0, 1)
    age = np.clip(np.round(rng.normal(27.5, 4.8, size=count)), 18, 41).astype(int)
    return pd.DataFrame({
        "Pos": ["GK"] * count,
        "Comp": leagues,
        "Squad": squads,
        "Age": age.astype(float),
        "Min": minutes,
        "90s": ninety_s,
        "Gls": np.zeros(count, dtype=int),
        "Ast": rng.binomial(1, 0.04, size=count),
        "G+A/90": np.round(rng.uniform(0.0, 0.02, size=count), 3),
        "xG/90": np.zeros(count),
        "xAG/90": np.round(rng.uniform(0.0, 0.01, size=count), 3),
        "SoT/90": np.zeros(count),
        "KP/90": np.round(rng.uniform(0.0, 0.05, size=count), 3),
        "PrgP/90": np.round(rng.uniform(0.0, 0.6, size=count), 3),
        "PrgC/90": np.zeros(count),
        "Tkl+Int/90": np.round(rng.uniform(0.0, 0.25, size=count), 3),
        "Cmp%": np.round(np.clip(rng.normal(72.5, 8.5, size=count), 45.0, 92.0), 1),
    })


def generate_raw_dataset(output_path: Path, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    # Exact clean outfield counts: 600 FW, 882 MF, 867 DF = 2,349
    df_fw = _generate_outfield_group(rng, "FW", 600, low_min=False)
    df_mf = _generate_outfield_group(rng, "MF", 882, low_min=False)
    df_df = _generate_outfield_group(rng, "DF", 867, low_min=False)

    # 257 low-minute outfield players (<450 mins)
    df_low_fw = _generate_outfield_group(rng, "FW", 75, low_min=True)
    df_low_mf = _generate_outfield_group(rng, "MF", 98, low_min=True)
    df_low_df = _generate_outfield_group(rng, "DF", 84, low_min=True)

    # 233 Goalkeepers
    df_gk = _generate_goalkeepers(rng, 233)

    # Combine 2,839 unique players
    df_unique = pd.concat(
        [df_fw, df_mf, df_df, df_low_fw, df_low_mf, df_low_df, df_gk],
        ignore_index=True,
    )
    df_unique = df_unique.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    # Assign unique Player_ID and Player names
    n_unique = len(df_unique)
    player_ids = [f"FB25_{i+1:04d}" for i in range(n_unique)]
    names = []
    used = set()
    for i in range(n_unique):
        for attempt in range(50):
            fn = FIRST_NAMES[(i * 7 + attempt * 13) % len(FIRST_NAMES)].capitalize()
            ln = LAST_NAMES[(i * 11 + attempt * 5 + i // 37) % len(LAST_NAMES)]
            cand = f"{fn} {ln}" if attempt == 0 else f"{fn} {ln} {chr(65 + (attempt % 26))}."
            if cand not in used:
                used.add(cand)
                names.append(cand)
                break

    df_unique.insert(0, "Player", names)
    df_unique.insert(0, "Player_ID", player_ids)

    # Inject exact 84 missing values: Cmp% (64), xG/90 (18), Age (2)
    cmp_idx = rng.choice(n_unique, size=64, replace=False)
    xg_idx = rng.choice(n_unique, size=18, replace=False)
    age_idx = rng.choice(n_unique, size=2, replace=False)
    df_unique.loc[cmp_idx, "Cmp%"] = np.nan
    df_unique.loc[xg_idx, "xG/90"] = np.nan
    df_unique.loc[age_idx, "Age"] = np.nan

    # Append 14 mid-season transfer duplicates -> 2,853 raw rows
    dup_rows = df_unique.sample(n=14, random_state=seed + 1).copy()
    df_raw = pd.concat([df_unique, dup_rows], ignore_index=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_raw.to_csv(output_path, index=False)
    return df_raw


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    out = root / "data" / "raw_top5_leagues_2025_2026.csv"
    df = generate_raw_dataset(out)
    print(f"Generated {len(df):,} raw rows -> {out}")
