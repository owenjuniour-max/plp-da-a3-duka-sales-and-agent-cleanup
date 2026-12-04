"""Reusable data-cleaning pipeline for the Mobile Money Agent Network dataset."""

from typing import List, Tuple
import pandas as pd


def clean_agent_data(
    txns: pd.DataFrame, agents: pd.DataFrame
) -> Tuple[pd.DataFrame, List[str]]:
    """
    Audit, clean, validate, and merge mobile money agent transactions.

    Rules applied programmatically with no hard-coded row numbers:
    1. Uniqueness: Drop duplicate txn_id rows, keeping the first occurrence.
    2. Consistency: Strip whitespace and standardise txn_type into 'Deposit' and 'Withdrawal',
       checking isna() as well as non-standard casing/spacing.
    3. Validity & Completeness (amount): Coerce invalid/missing amounts to NaN,
       flag missing entries in amount_imputed BEFORE imputing with the median.
    4. Validity (txn_date): Parse mixed 'YYYY-MM-DD' and 'YYYY/MM/DD' formats to datetime.
    5. Outliers: Compute Q1, Q3, and IQR fences to flag suspicious amounts in is_outlier
       without dropping potentially valid high-value float transactions.
    6. Merge & Referential Integrity: Left-join onto agents on agent_id using
       validate='many_to_one', preserve unknown-agent transactions, and label county='Unknown'.

    Parameters
    ----------
    txns : pd.DataFrame
        Raw agent transactions DataFrame.
    agents : pd.DataFrame
        Agent register DataFrame containing agent_id, county, and onboarded.

    Returns
    -------
    tuple[pd.DataFrame, list[str]]
        clean_df : Cleaned, merged transactions DataFrame.
        log      : List of human-readable audit log entries describing every change.
    """
    log: List[str] = []
    out = txns.copy()
    raw_count = len(out)
    log.append(f"Loaded {raw_count} raw transaction rows and {len(agents)} registered agents")

    # 1. Uniqueness: remove duplicate txn_id rows
    out = out.drop_duplicates(subset=["txn_id"], keep="first").copy()
    removed_dups = raw_count - len(out)
    log.append(f"Removed {removed_dups} duplicate txn_id rows ({len(out)} unique transactions remain)")

    # 2. Consistency: standardise txn_type to 'Deposit' and 'Withdrawal'
    missing_type = int(out["txn_type"].isna().sum())
    cleaned_type = out["txn_type"].fillna("Unknown").astype(str).str.strip().str.title()
    non_std_mask = ~out["txn_type"].isin(["Deposit", "Withdrawal"])
    n_non_std = int(non_std_mask.sum())
    out["txn_type"] = cleaned_type.where(cleaned_type.isin(["Deposit", "Withdrawal"]), "Unknown")
    log.append(
        f"Standardised {n_non_std} non-standard txn_type values ({missing_type} missing) into 'Deposit' and 'Withdrawal'"
    )

    # 3. Validity & Completeness: numeric amount, flag first, then impute with median
    numeric_amt = pd.to_numeric(
        out["amount"].astype(str).str.replace(",", "", regex=False).str.strip(),
        errors="coerce",
    )
    out["amount_imputed"] = numeric_amt.isna()
    n_imputed = int(out["amount_imputed"].sum())
    median_amt = float(numeric_amt.median())
    out["amount"] = numeric_amt.fillna(median_amt)
    log.append(
        f"Flagged and imputed {n_imputed} missing/invalid ('N/A') amounts with median KES {median_amt:,.0f}"
    )

    # 4. Validity: standardise mixed date separators and convert to datetime
    n_slash_dates = int(out["txn_date"].astype(str).str.contains("/", na=False).sum())
    out["txn_date"] = pd.to_datetime(
        out["txn_date"].astype(str).str.replace("/", "-", regex=False),
        errors="coerce",
    )
    log.append(f"Normalised {n_slash_dates} slash-formatted dates and parsed txn_date to datetime")

    # 5. Outliers: IQR fences
    q1, q3 = out["amount"].quantile([0.25, 0.75])
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    out["is_outlier"] = (out["amount"] < lower_fence) | (out["amount"] > upper_fence)
    n_outliers = int(out["is_outlier"].sum())
    log.append(
        f"Flagged {n_outliers} IQR outliers (outside KES {lower_fence:,.0f} to KES {upper_fence:,.0f}) for review without deletion"
    )

    # 6. Merge with agent register (left join preserves unknown-agent rows for audit)
    known_ids = set(agents["agent_id"].astype(str))
    n_unknown_agents = int((~out["agent_id"].astype(str).isin(known_ids)).sum())
    clean_df = out.merge(
        agents[["agent_id", "county", "onboarded"]],
        on="agent_id",
        how="left",
        validate="many_to_one",
    )
    clean_df["county"] = clean_df["county"].fillna("Unknown")
    log.append(
        f"Left-joined agent register (rows={len(clean_df)}); preserved {n_unknown_agents} transactions with unregistered agent_id as county='Unknown'"
    )

    return clean_df, log
