# data_curation.py
import pandas as pd
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

# -------------------------------
# Utility Functions
# -------------------------------

def load_csv(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    return pd.read_csv(path)

def compute_rdkit_descriptors(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None

    descriptors = {
        "MolWt": Descriptors.MolWt(mol),
        "LogP": Descriptors.MolLogP(mol),
        "NumHAcceptors": rdMolDescriptors.CalcNumHBA(mol),
        "NumHDonors": rdMolDescriptors.CalcNumHBD(mol),
        "TPSA": rdMolDescriptors.CalcTPSA(mol),
    }

    return descriptors

# -------------------------------
# Toxicity Dataset Pipeline
# -------------------------------

def curate_toxicity_data(etox_path, tgt_path):
    etox = load_csv(etox_path)
    tgates = load_csv(tgt_path)

    # Standardize identifiers
    etox["SMILES"] = etox["SMILES"].str.strip()
    tgates["SMILES"] = tgates["SMILES"].str.strip()

    # Merge datasets on SMILES (or InChIKey)
    merged = pd.merge(etox, tgates, on="SMILES", how="outer")

    # Clean missing values
    merged = merged.dropna(subset=["SMILES"])

    # Generate RDKit descriptors
    merged["rdkit_desc"] = merged["SMILES"].apply(compute_rdkit_descriptors)

    # Organ toxicity labels (binary/multi-class)
    merged["tox_label"] = merged["Organ"].astype(str)

    return merged

# -------------------------------
# ADR Dataset Pipeline
# -------------------------------

def curate_adr_data(faers_path, clinical_path):
    faers = load_csv(faers_path)
    clinical = load_csv(clinical_path)

    # Normalize drug names
    faers["drug"] = faers["drug"].str.upper()
    clinical["drug"] = clinical["drug"].str.upper()

    # Deduplicate FAERS cases
    faers = faers.drop_duplicates(subset=["patient_id", "drug", "event"])

    # Merge datasets
    merged = pd.concat([faers, clinical], ignore_index=True)

    # Map MedDRA terms
    merged["event"] = merged["event"].str.title()

    # Features: frequency metrics
    prr = merged.groupby("event").size() / len(merged)
    merged["PRR"] = merged["event"].map(prr)

    return merged

# -------------------------------
# Enrich DDI Dataset with Drug Information
# -------------------------------
def enrich_ddi_with_drug_info(ddi_df, drug_info_path):
    info_df = load_csv(drug_info_path)
    # Standardize drug names for join
    info_df["drug_name"] = info_df["drug_name"].str.upper()
    info_df["drug_id"] = info_df["drug_id"].str.upper()
    # Merge SMILES and other info for drug1
    ddi_df = ddi_df.merge(info_df[["drug_id", "smiles"]], left_on="drug1", right_on="drug_id", how="left")
    ddi_df = ddi_df.rename(columns={"smiles": "drug1_smiles"})
    ddi_df = ddi_df.drop(columns=["drug_id"])
    # Merge SMILES and other info for drug2
    ddi_df = ddi_df.merge(info_df[["drug_id", "smiles"]], left_on="drug2", right_on="drug_id", how="left")
    ddi_df = ddi_df.rename(columns={"smiles": "drug2_smiles"})
    ddi_df = ddi_df.drop(columns=["drug_id"])
    return ddi_df

# -------------------------------
# DDI Dataset Pipeline
# -------------------------------

def curate_ddi_data(drugbank_path, predicted_path, drug_info_path=None):
    db = load_csv(drugbank_path)
    pred = load_csv(predicted_path)

    db["drug1"] = db["drug1"].str.upper()
    db["drug2"] = db["drug2"].str.upper()

    pred["drug1"] = pred["drug1"].str.upper()
    pred["drug2"] = pred["drug2"].str.upper()

    # Merge known + predicted DDIs
    merged = pd.concat([db, pred], ignore_index=True)

    # Compute chemical similarity placeholder (later RDKit FP)
    def simple_similarity(row):
        return 1 if row["drug1_class"] == row["drug2_class"] else 0

    merged["chem_similarity"] = merged.apply(simple_similarity, axis=1)

    # Labels: interaction severity
    merged["label"] = merged["severity"].fillna("unknown")

    # Enrich with drug info if provided
    if drug_info_path:
        merged = enrich_ddi_with_drug_info(merged, drug_info_path)

    return merged

# -------------------------------
# MUDI DDI Dataset Pipeline
# -------------------------------

def curate_mudi_ddi_data(train_path, test_path, drug_info_path=None):
    train = load_csv(train_path)
    test = load_csv(test_path)
    # Concatenate train and test
    merged = pd.concat([train, test], ignore_index=True)
    # Standardize drug names
    merged["drug1"] = merged["Drug1"].str.replace("Compound::", "").str.upper()
    merged["drug2"] = merged["Drug2"].str.replace("Compound::", "").str.upper()
    merged["interaction_type"] = merged["Interaction"]
    # Optionally enrich with drug_info.json (SMILES, etc.)
    if drug_info_path:
        import json
        with open(drug_info_path, "r") as f:
            drug_info = json.load(f)
        merged["drug1_smiles"] = merged["drug1"].map(lambda x: drug_info.get(x, {}).get("smiles", ""))
        merged["drug2_smiles"] = merged["drug2"].map(lambda x: drug_info.get(x, {}).get("smiles", ""))
    return merged

# -------------------------------
# Master Curator
# -------------------------------

def build_global_knowledge_base(
    etox_path=None, tgates_path=None,
    faers_path=None, clinical_path=None,
    drugbank_path=None, predicted_ddi_path=None,
    drug_info_path=None,
    mudi_train_path=None, mudi_test_path=None, mudi_drug_info_path=None
):
    kb = {}

    if etox_path and tgates_path:
        kb["toxicity"] = curate_toxicity_data(etox_path, tgates_path)

    # Integrate new faers.csv for ADR agent
    if faers_path and not clinical_path:
        kb["adr"] = curate_adr_data(faers_path, None)

    if faers_path and clinical_path:
        kb["adr"] = curate_adr_data(faers_path, clinical_path)

    if drugbank_path and predicted_ddi_path:
        kb["ddi"] = curate_ddi_data(drugbank_path, predicted_ddi_path, drug_info_path)

    if mudi_train_path and mudi_test_path:
        kb["mudi_ddi"] = curate_mudi_ddi_data(mudi_train_path, mudi_test_path, mudi_drug_info_path)

    return kb
