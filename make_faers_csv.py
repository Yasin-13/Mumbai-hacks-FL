import pandas as pd

# File paths
DRUG_PATH = "drug2025q2.csv/drug2025q2.csv"
REAC_PATH = "reac2025q2.csv/reac2025q2.csv"
DEMO_PATH = "demo2025q2.csv/demo2025q2.csv"  # Not strictly needed for ADR agent
OUTPUT_PATH = "faers.csv"

# Load CSVs (use chunks if files are very large)
drug = pd.read_csv(DRUG_PATH)
reac = pd.read_csv(REAC_PATH)

# Normalize columns
if "primaryid" in drug.columns:
    drug = drug.rename(columns={"primaryid": "patient_id"})
if "drugname" in drug.columns:
    drug = drug.rename(columns={"drugname": "drug"})
if "primaryid" in reac.columns:
    reac = reac.rename(columns={"primaryid": "patient_id"})
if "pt" in reac.columns:
    reac = reac.rename(columns={"pt": "event"})

# Merge drug × event by patient_id
merged = pd.merge(drug, reac, on="patient_id", how="inner")

# Deduplicate cases
merged = merged.drop_duplicates(subset=["patient_id", "drug", "event"])

# Uppercase normalization to match ADR pipeline
merged["drug"] = merged["drug"].astype(str).str.upper()
merged["event"] = merged["event"].astype(str).str.title()

# Select only required columns
faers = merged[["patient_id", "drug", "event"]]
faers.to_csv(OUTPUT_PATH, index=False)
print(f"FAERS dataset saved as {OUTPUT_PATH}")
print(f"Rows: {len(faers)}")
