"""
apriori.py  –  Association Rule Mining using the Apriori Algorithm
-------------------------------------------------------------------
Data Mining Technique #3 (alongside K-Means clustering and Random
Forest prediction already in the project).

What is Apriori?
----------------
Apriori is a classic data-mining algorithm used to discover frequent
item-sets (co-occurring attributes) in transactional data and then
generate "IF … THEN …" association rules from those item-sets.

How it works here:
  1. Each crime record is treated as a "transaction".
  2. Attributes like crime_type, location_description, and city are
     each converted into binary (0/1) columns using one-hot encoding.
  3. Apriori finds combinations of attributes that appear together in
     at least `min_support` fraction of all records.
  4. From those frequent item-sets we derive rules such as:
       IF location=Street AND city=Mumbai  THEN crime=Theft
     that meet a minimum confidence threshold.
  5. The top rules (sorted by confidence, then lift) are returned.

Usage:
    from apriori import get_association_rules
    rules = get_association_rules(city="Mumbai")
"""

import os
import warnings

import pandas as pd

# ── mlxtend provides the Apriori implementation ───────────────────────────────
try:
    from mlxtend.frequent_patterns import apriori, association_rules
    HAS_MLXTEND = True
except ImportError:
    HAS_MLXTEND = False
    warnings.warn(
        "[apriori.py] mlxtend not installed. "
        "Run: pip install mlxtend  — returning empty rules.",
        stacklevel=2,
    )

# ── Path to the metropolitan city crime dataset ───────────────────────────────
_DATA_PATH = os.path.join(
    os.path.dirname(__file__), "..", "data", "crime_dataset_metropolitan_city.csv"
)

# ── Apriori hyper-parameters ──────────────────────────────────────────────────
# With 2000 rows and ~41 one-hot columns the max single-item support is ~21 %.
# Cross-category pairs (location × city) are ~1-4 %, so we use tight thresholds.
MIN_SUPPORT    = 0.01   # 1 % – minimum item-set frequency across all 2 000 records
MIN_CONFIDENCE = 0.20   # 20 % minimum confidence
TOP_N          = 10     # number of rules to return


def _load_and_encode(crime_type: str | None = None, city: str | None = None) -> pd.DataFrame:
    """
    Load the dataset, apply optional filters, and return a one-hot encoded
    boolean DataFrame suitable for the mlxtend Apriori function.

    Each row = one crime record.
    Each column = one attribute value, e.g. 'crime_type=Theft' (True/False).
    """
    # ── 1. Load raw data ──────────────────────────────────────────────────────
    df = pd.read_csv(_DATA_PATH)

    # ── 2. Keep relevant categorical columns (plus optional time bucket) ────────
    available_cols = [c for c in ["crime_type", "location_description", "city", "time"] if c in df.columns]
    df = df[available_cols].copy()

    # ── 3. Handle missing values ──────────────────────────────────────────────
    df.dropna(subset=["crime_type", "location_description", "city"], inplace=True)

    for col in ["crime_type", "location_description", "city"]:
        df[col] = df[col].astype(str).str.strip()

    # ── 3b. Derive a time_of_day bucket from the 'time' column if available ────
    #   Morning: 06-11  |  Afternoon: 12-17  |  Evening: 18-21  |  Night: 22-05
    if "time" in df.columns:
        def _time_bucket(t):
            try:
                hour = int(str(t).split(":")[0])
                if 6  <= hour <= 11: return "Morning"
                if 12 <= hour <= 17: return "Afternoon"
                if 18 <= hour <= 21: return "Evening"
                return "Night"
            except Exception:
                return None
        df["time_of_day"] = df["time"].apply(_time_bucket)
        df.dropna(subset=["time_of_day"], inplace=True)

    # ── 4. Optional filtering ─────────────────────────────────────────────────
    if crime_type and crime_type.lower() not in ("all", ""):
        df = df[df["crime_type"].str.lower() == crime_type.lower()]
    if city and city.lower() not in ("all", ""):
        df = df[df["city"].str.lower() == city.lower()]

    if df.empty:
        return pd.DataFrame()

    # ── 5. Prefix each value so column names are self-explanatory ─────────────
    #   e.g.  crime_type  "Theft"           → "crime=Theft"
    #         location_description "Street" → "location=Street"
    #         city "Mumbai"                 → "city=Mumbai"
    #         time_of_day "Night"           → "time=Night"
    prefix_map = {
        "crime_type":            "crime",
        "location_description":  "location",
        "city":                  "city",
    }
    if "time_of_day" in df.columns:
        prefix_map["time_of_day"] = "time"

    encoded_parts = []
    for col, prefix in prefix_map.items():
        dummies = pd.get_dummies(df[col].apply(lambda v: f"{prefix}={v}"))
        encoded_parts.append(dummies)

    # Concatenate all one-hot columns; fill any NaN introduced by concat with False
    encoded = pd.concat(encoded_parts, axis=1).fillna(False).astype(bool)
    return encoded


def _format_rules(rules_df: pd.DataFrame) -> list[dict]:
    """
    Convert the mlxtend rules DataFrame into the clean JSON-friendly format:

    [
      {
        "if":         ["location=Street", "city=Mumbai"],
        "then":       "crime=Theft",
        "support":    0.12,
        "confidence": 0.65,
        "lift":       1.82
      },
      ...
    ]

    Priority:
      1. Rules whose single consequent is crime=<type>  (most useful)
      2. Rules where crime= appears anywhere in antecedents OR consequents,
         revealing location/time context for a crime (still actionable)
    Duplicate rules are removed.
    """
    crime_rules  = []   # preferred: predict crime type
    other_rules  = []   # secondary: other patterns
    seen         = set()

    for _, row in rules_df.iterrows():
        antecedents  = sorted(list(row["antecedents"]))
        consequents  = list(row["consequents"])
        key          = (tuple(antecedents), tuple(sorted(consequents)))
        if key in seen:
            continue
        seen.add(key)

        entry = {
            "if":         antecedents,
            "then":       consequents[0] if len(consequents) == 1 else " & ".join(sorted(consequents)),
            "support":    round(float(row["support"]),    4),
            "confidence": round(float(row["confidence"]), 4),
            "lift":       round(float(row["lift"]),       4),
        }

        if len(consequents) == 1 and consequents[0].startswith("crime="):
            crime_rules.append(entry)
        else:
            other_rules.append(entry)

    # Crime-predicting rules first, then others (both sorted by confidence)
    return crime_rules + other_rules


def get_association_rules(
    crime_type: str | None = None,
    city:       str | None = None,
) -> list[dict]:
    """
    Run the Apriori algorithm on the metropolitan crime dataset and return
    up to TOP_N association rules sorted by confidence (descending).

    Parameters
    ----------
    crime_type : str, optional
        Filter records to this crime type before mining (e.g. "Theft").
        Pass None or "all" to use the full dataset.
    city : str, optional
        Filter records to this city before mining (e.g. "Mumbai").
        Pass None or "all" to use the full dataset.

    Returns
    -------
    list of dict  –  see _format_rules() for the dict structure.
    """
    # ── Guard: return empty list if mlxtend is missing ────────────────────────
    if not HAS_MLXTEND:
        return []

    # ── 1. Load and encode data ───────────────────────────────────────────────
    encoded = _load_and_encode(crime_type=crime_type, city=city)
    if encoded.empty:
        return []

    # ── 2. Run Apriori to find frequent item-sets ─────────────────────────────
    #   min_support controls how common a pattern must be to be considered.
    #   use_colnames=True keeps readable column names in the output.
    #   max_len=3: at most 2 antecedents + 1 consequent for readable rules.
    try:
        frequent_itemsets = apriori(
            encoded,
            min_support=MIN_SUPPORT,
            use_colnames=True,
            max_len=3,
        )
    except Exception:
        return []

    if frequent_itemsets.empty:
        return []

    # ── 3. Derive association rules ───────────────────────────────────────────
    #   We use lift ≥ 1 (positive correlation) as secondary filter.
    try:
        rules = association_rules(
            frequent_itemsets,
            metric="confidence",
            min_threshold=MIN_CONFIDENCE,
            num_itemsets=len(frequent_itemsets),  # required in mlxtend ≥ 0.23
        )
    except TypeError:
        # Older mlxtend versions don't have num_itemsets kwarg
        rules = association_rules(
            frequent_itemsets,
            metric="confidence",
            min_threshold=MIN_CONFIDENCE,
        )

    if rules.empty:
        return []

    # ── 4. Keep only positively correlated rules (lift > 1) ──────────────────
    rules = rules[rules["lift"] > 1.0]

    if rules.empty:
        return []

    # ── 5. Sort: crime-predicting rules first, then by confidence & lift ──────
    rules["_crime_conseq"] = rules["consequents"].apply(
        lambda cs: 1 if (len(cs) == 1 and list(cs)[0].startswith("crime=")) else 0
    )
    rules = rules.sort_values(
        ["_crime_conseq", "confidence", "lift"], ascending=[False, False, False]
    ).head(TOP_N * 5)

    # ── 6. Format and return ──────────────────────────────────────────────────
    formatted = _format_rules(rules)
    return formatted[:TOP_N]


# ── Quick smoke test when run directly ───────────────────────────────────────
if __name__ == "__main__":
    print("Running Apriori on full dataset …")
    results = get_association_rules()
    if not results:
        print("No rules found (check mlxtend installation or dataset path).")
    else:
        for i, rule in enumerate(results, 1):
            print(f"\n  Rule #{i}")
            print(f"    IF   : {rule['if']}")
            print(f"    THEN : {rule['then']}")
            print(f"    Conf : {rule['confidence']*100:.1f}%  |  Support: {rule['support']*100:.2f}%  |  Lift: {rule['lift']:.2f}")
