#!/usr/bin/env python3
"""
BioRisk Analyzer - Multi-Agent Drug Safety System
Main execution script for testing the drug safety analysis pipeline.
"""

import os
import sys
from pathlib import Path
import pandas as pd

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from llm_init import llm
from define_agents import DrugSafetyCrew
from data_curation import build_global_knowledge_base
from agents import KB

def initialize_knowledge_base():
    """Initialize the knowledge base with available datasets."""
    print("Initializing knowledge base...")
    
    # Check for available datasets
    datasets_dir = Path("datasets")
    faers_path = datasets_dir / "faers.csv"
    
    if faers_path.exists():
        print(f"Loading FAERS data from {faers_path}")
        # Update the global KB with FAERS data
        faers_df = pd.read_csv(faers_path)
        KB["adr"] = faers_df
        print(f"Loaded {len(faers_df)} FAERS records")
    
    # Load toxic-agent.csv as toxicity data
    toxic_path = Path("toxic-agent.csv")
    if toxic_path.exists():
        print(f"Loading toxicity data from {toxic_path}")
        toxic_df = pd.read_csv(toxic_path)
        # Rename columns to match expected schema
        if 'SMILES' not in toxic_df.columns and len(toxic_df.columns) >= 2:
            # Assume first column is drug name, second is SMILES
            toxic_df.columns = ['drug_name', 'SMILES', 'organ', 'toxicity_score', 'severity', 'effect']
        KB["toxicity"] = toxic_df
        print(f"Loaded {len(toxic_df)} toxicity records")
    
    print("Knowledge base initialization complete!")

def test_safety_system():
    """Test the drug safety analysis system."""
    print("\n" + "="*60)
    print("BIORISK ANALYZER - DRUG SAFETY SYSTEM TEST")
    print("="*60)
    
    # Initialize knowledge base
    initialize_knowledge_base()
    
    # Create the drug safety crew
    crew = DrugSafetyCrew()
    
    # Test parameters
    test_chemical = "CN(CC1=CN=C2C(=N1)C(=NC(=N2)N)N)C3=CC=C(C=C3)C(=O)NC(CCC(=O)O)C(=O)O"  # Methotrexate SMILES
    test_descriptors = {"MolWt": 454.44, "LogP": -1.85, "NumHAcceptors": 12, "NumHDonors": 5}
    test_biomarkers = {"ALT": "elevated", "AST": "elevated", "bilirubin": "normal"}
    test_population = {"age_range": "45-65", "sex": "mixed", "comorbidities": ["hypertension"]}
    test_signals = ["hepatotoxicity", "GI distress"]
    test_other_drugs = ["aspirin", "warfarin"]
    test_pkpd = {"CYP_inhibition": "moderate", "protein_binding": "high"}
    test_question = "Analyze the safety profile of this chemotherapy drug"
    
    print(f"\nTesting with chemical: Methotrexate")
    print(f"Question: {test_question}")
    
    try:
        # Run the complete safety analysis
        result = crew.run(
            llm=llm,
            chemical=test_chemical,
            descriptors=test_descriptors,
            biomarkers=test_biomarkers,
            population=test_population,
            signals=test_signals,
            other_drugs=test_other_drugs,
            pkpd=test_pkpd,
            user_question=test_question
        )
        
        print("\n" + "-"*40)
        print("ANALYSIS RESULTS:")
        print("-"*40)
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print("✅ Safety check passed!")
            print(f"\n🧪 Toxicity Analysis:")
            print(result.get('toxicity', 'No toxicity analysis available'))
            
            print(f"\n⚠️  ADR Analysis:")
            print(result.get('adr', 'No ADR analysis available'))
            
            print(f"\n💊 Drug Interaction Analysis:")
            print(result.get('ddi', 'No DDI analysis available'))
            
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()

def interactive_mode():
    """Run the system in interactive mode."""
    print("\n" + "="*60)
    print("INTERACTIVE MODE - Enter your own parameters")
    print("="*60)
    
    initialize_knowledge_base()
    crew = DrugSafetyCrew()
    
    while True:
        print("\nEnter drug information (or 'quit' to exit):")
        
        chemical = input("Chemical SMILES (or drug name): ").strip()
        if chemical.lower() == 'quit':
            break
            
        question = input("Your question about this drug: ").strip()
        if not question:
            question = "Analyze the safety profile of this drug"
        
        # Simple defaults for testing
        descriptors = {"MolWt": 300, "LogP": 2.0}
        biomarkers = {"general": "normal"}
        population = {"age_range": "adult", "sex": "mixed"}
        signals = ["general_monitoring"]
        other_drugs = []
        pkpd = {"general": "standard"}
        
        try:
            result = crew.run(
                llm=llm,
                chemical=chemical,
                descriptors=descriptors,
                biomarkers=biomarkers,
                population=population,
                signals=signals,
                other_drugs=other_drugs,
                pkpd=pkpd,
                user_question=question
            )
            
            print("\n" + "-"*40)
            print("ANALYSIS RESULTS:")
            print("-"*40)
            
            if "error" in result:
                print(f"❌ {result['error']}")
            else:
                for key, value in result.items():
                    print(f"\n{key.upper()}: {value}")
                    
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    print("BioRisk Analyzer - Multi-Agent Drug Safety System")
    print("Choose mode:")
    print("1. Run test analysis")
    print("2. Interactive mode")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "1":
        test_safety_system()
    elif choice == "2":
        interactive_mode()
    else:
        print("Invalid choice. Running test analysis...")
        test_safety_system()
    
    print("\nThank you for using BioRisk Analyzer!")