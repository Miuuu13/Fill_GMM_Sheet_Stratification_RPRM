import os
import numpy as np
import pandas as pd
from typing import List, Tuple, Optional

# ----------------------------
# INPUT / OUTPUT
# ----------------------------
EVENTS_CSV = "/home/manuela/Projects/PROJECT_FromCoords2FearNeuroTrace/all_freezing_events_csv_0_7_20251008.csv"
GMM_EMPTY_CSV = "/home/manuela/Projects/PROJECT_FromCoords2FearNeuroTrace/gmm_empty.csv"
OUTPUT_CSV = "gmm_filled_hab.csv"  # saved in CWD

# If True: treat s1/s2 as present for all animals; empty bouts => 0.0 (not NaN)
# If False: empty bouts => NaN (cannot distinguish 0 freezing vs missing session)
ASSUME_S1_S2_EXIST = True

# ----------------------------
# TIME WINDOWS
# ----------------------------
HAB_LEN = 180.0  # first 180s

CSM_WINDOWS: List[Tuple[float, float]] = [
    (180, 210), (360, 390), (540, 570), (720, 750), (900, 930)
]
CSP_WINDOWS: List[Tuple[float, float]] = [
    (270, 300), (450, 480), (630, 660), (810, 840), (990, 1020)
]

# ----------------------------
# TARGET COLUMNS
# ----------------------------
# s1 (C2)
COL_S1_HAB = "Freezing_Hb_C2_Hb"
COL_S1_CSM = [f"Freezing_Hb_C2_7.4kHz_{i}"  for i in range(1,6)]
COL_S1_CSP = [f"Freezing_Hb_C2_12.4kHz_{i}" for i in range(1,6)]

# s2 (C3)
COL_S2_HAB = "Freezing_Hb_C3_Hb"
COL_S2_CSM = [f"Freezing_Hb_C3_7.4kHz_{i}"  for i in range(1,6)]
COL_S2_CSP = [f"Freezing_Hb_C3_12.4kHz_{i}" for i in range(1,6)]

ALL_TARGET_COLS = [COL_S1_HAB, *COL_S1_CSM, *COL_S1_CSP,
                   COL_S2_HAB, *COL_S2_CSM, *COL_S2_CSP]

# ----------------------------
# HELPERS
# ----------------------------
def interval_overlap(a_start: float, a_end: float, b_start: float, b_end: float) -> float:
    return max(0.0, min(a_end, b_end) - max(a_start, b_start))

def _split_animal_key(animal_key: str) -> Optional[Tuple[str, str]]:
    if "_" not in animal_key:
        return None
    a_id_str, batch = animal_key.split("_", 1)
    # normalize
    return a_id_str.strip(), batch.strip().upper()

def _norm_animal_id(x: str) -> str:
    # robust normalization: keep digits only (handles "955" vs "955.0")
    s = str(x).strip()
    # if integer-like float, drop decimals
    try:
        f = float(s)
        if f.is_integer():
            return str(int(f))
    except Exception:
        pass
    # else, just strip leading zeros/spaces
    return s.lstrip().rstrip()

def freezing_percent_in_window(events_df: pd.DataFrame,
                               animal_key: str,
                               session: str,
                               window: Tuple[float, float],
                               assume_present: bool = False) -> Optional[float]:
    start_sec, end_sec = float(window[0]), float(window[1])
    if end_sec <= start_sec:
        return np.nan

    ak = _split_animal_key(animal_key)
    if ak is None:
        return np.nan
    a_id_str, batch = ak

    # filter
    sub = events_df[
        (events_df["animal_id"] == a_id_str)
        & (events_df["batch"] == batch)
        & (events_df["session"] == session.lower().strip())
    ]

    if sub.empty:
        # no bouts found for this session
        # return 0.0 if we assume session exists; otherwise NaN
        return 0.0 if assume_present else np.nan

    s = sub["freezing_start_sec"].to_numpy(dtype=float)
    e = sub["freezing_end_sec"].to_numpy(dtype=float)
    total_overlap = float(np.sum([interval_overlap(si, ei, start_sec, end_sec) for si, ei in zip(s, e)]))
    window_len = end_sec - start_sec
    return 100.0 * (total_overlap / window_len) if window_len > 0 else np.nan

def freezing_percent_many_windows(events_df: pd.DataFrame,
                                  animal_key: str,
                                  session: str,
                                  windows: List[Tuple[float, float]],
                                  assume_present: bool = False) -> List[Optional[float]]:
    return [freezing_percent_in_window(events_df, animal_key, session, w, assume_present) for w in windows]

def get_hab_freezing(events_df: pd.DataFrame, animal_key: str, session: str, hab_len: float = HAB_LEN,
                     assume_present: bool = False) -> Optional[float]:
    return freezing_percent_in_window(events_df, animal_key, session, (0.0, float(hab_len)), assume_present)

# ----------------------------
# LOAD & NORMALIZE EVENTS
# ----------------------------
events = pd.read_csv(
    EVENTS_CSV,
    dtype={
        "idx": "Int64",
        "animal_id": str,
        "batch": str,
        "session": str,
        "rp": str,
        "freezing_start_frame": "Int64",
        "freezing_end_frame": "Int64",
        "freezing_start_sec": float,
        "freezing_end_sec": float,
        "freezing_duration_sec": float,
    }
)

# Normalize key fields to avoid mismatches
events["animal_id"] = events["animal_id"].apply(_norm_animal_id)
events["batch"] = events["batch"].astype(str).str.strip().str.upper()
events["session"] = events["session"].astype(str).str.strip().str.lower()

gmm = pd.read_csv(GMM_EMPTY_CSV)

if "animal_key" not in gmm.columns:
    raise ValueError("gmm_empty.csv must contain an 'animal_key' column like '1002_B'.")

# Ensure target columns exist
for col in ALL_TARGET_COLS:
    if col not in gmm.columns:
        gmm[col] = np.nan

# ----------------------------
# FILL S1 (C2) AND S2 (C3)
# ----------------------------
for i, row in gmm.iterrows():
    ak = str(row["animal_key"]).strip()  # e.g., '1002_B'

    # s1
    gmm.at[i, COL_S1_HAB] = get_hab_freezing(events, ak, session="s1", hab_len=HAB_LEN,
                                             assume_present=ASSUME_S1_S2_EXIST)
    s1_csm_vals = freezing_percent_many_windows(events, ak, session="s1", windows=CSM_WINDOWS,
                                                assume_present=ASSUME_S1_S2_EXIST)
    for col, val in zip(COL_S1_CSM, s1_csm_vals):
        gmm.at[i, col] = val
    s1_csp_vals = freezing_percent_many_windows(events, ak, session="s1", windows=CSP_WINDOWS,
                                                assume_present=ASSUME_S1_S2_EXIST)
    for col, val in zip(COL_S1_CSP, s1_csp_vals):
        gmm.at[i, col] = val

    # s2
    gmm.at[i, COL_S2_HAB] = get_hab_freezing(events, ak, session="s2", hab_len=HAB_LEN,
                                             assume_present=ASSUME_S1_S2_EXIST)
    s2_csm_vals = freezing_percent_many_windows(events, ak, session="s2", windows=CSM_WINDOWS,
                                                assume_present=ASSUME_S1_S2_EXIST)
    for col, val in zip(COL_S2_CSM, s2_csm_vals):
        gmm.at[i, col] = val
    s2_csp_vals = freezing_percent_many_windows(events, ak, session="s2", windows=CSP_WINDOWS,
                                                assume_present=ASSUME_S1_S2_EXIST)
    for col, val in zip(COL_S2_CSP, s2_csp_vals):
        gmm.at[i, col] = val

# ----------------------------
# SAVE
# ----------------------------
gmm.to_csv(OUTPUT_CSV, index=False)
print(f"Saved: {os.path.abspath(OUTPUT_CSV)}")
