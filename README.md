# BioRisk Analyzer - Multi-Agent Drug Safety System

A comprehensive drug safety analysis system using multiple AI agents to assess toxicity, adverse drug reactions (ADRs), and drug-drug interactions (DDIs).

## Features

- **Multi-Agent Architecture**: Specialized agents for different safety aspects
- **Toxicity Prediction**: Organ-level toxicity assessment
- **ADR Analysis**: Adverse drug reaction prediction
- **DDI Detection**: Drug-drug interaction analysis
- **Safety Guardrails**: Built-in safety checks for queries
- **LLM Integration**: Uses Groq API for intelligent analysis

## Quick Start

### 1. Setup Environment

```bash
# Install dependencies
python setup.py

# Or manually:
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file with your Groq API key:
```
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Run the System

```bash
# Run test analysis
python main.py

# Choose option 1 for test mode or option 2 for interactive mode
```

## System Architecture

### Agents

1. **SafetyAgent**: Validates query safety and compliance
2. **ToxicityAgent**: Predicts organ-level toxicity risks
3. **ADRAgent**: Analyzes adverse drug reaction patterns
4. **DDIAgent**: Identifies drug-drug interaction risks

### Data Sources

- **FAERS Data**: FDA Adverse Event Reporting System
- **Toxicity Database**: Chemical toxicity profiles
- **Drug Interaction Database**: Known DDI patterns

## Usage Examples

### Basic Analysis
```python
from main import initialize_knowledge_base
from define_agents import DrugSafetyCrew
from llm_init import llm

# Initialize system
initialize_knowledge_base()
crew = DrugSafetyCrew()

# Analyze a drug
result = crew.run(
    llm=llm,
    chemical="aspirin_smiles_here",
    descriptors={"MolWt": 180.16},
    biomarkers={"liver": "normal"},
    population={"age": "adult"},
    signals=["GI_irritation"],
    other_drugs=["warfarin"],
    pkpd={"CYP_inhibition": "none"},
    user_question="What are the safety risks?"
)
```

### Interactive Mode
Run `python main.py` and select option 2 for interactive analysis.

## File Structure

```
├── agents.py              # Core agent implementations
├── define_agents.py       # Agent class definitions
├── data_curation.py       # Data processing utilities
├── llm_layer.py          # LLM client wrapper
├── llm_init.py           # Prompt templates
├── main.py               # Main execution script
├── setup.py              # Environment setup
├── requirements.txt      # Dependencies
├── datasets/             # Data files
│   └── faers.csv        # Sample FAERS data
├── toxic-agent.csv      # Toxicity database
└── .env                 # API keys (create this)
```

## Data Format

### Toxicity Data (toxic-agent.csv)
```csv
drug_name,SMILES,organ,toxicity_score,severity,effect
Methotrexate,CN(CC1=...),liver,0.73,high,hepatotoxicity
```

### FAERS Data (datasets/faers.csv)
```csv
drug,patient_id,event,age,sex,outcome
METHOTREXATE,P001,hepatotoxicity,45,F,recovered
```

## Safety Features

- **Query Validation**: Blocks harmful or inappropriate requests
- **Data Privacy**: No patient-identifiable information processing
- **Ethical Guidelines**: Follows pharmaceutical safety standards
- **Error Handling**: Graceful handling of missing data

## API Integration

The system uses the Groq API for LLM capabilities. Ensure you have:
1. Valid Groq API key
2. Sufficient API credits
3. Network connectivity

## Troubleshooting

### Common Issues

1. **Import Errors**: Run `python setup.py` to install dependencies
2. **API Errors**: Check your GROQ_API_KEY in `.env`
3. **Missing Data**: System works with available datasets, missing files are handled gracefully
4. **Memory Issues**: Large datasets may require more RAM

### Error Messages

- `"Unsafe or prohibited query"`: Query blocked by safety agent
- `"Dataset not found"`: Missing data files (system continues with available data)
- `"API key not found"`: Check `.env` file configuration

## Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## License

This project is for educational and research purposes. Ensure compliance with local regulations when using for clinical applications.

## Disclaimer

This system is for research and educational purposes only. It should not be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult qualified healthcare professionals for medical decisions.