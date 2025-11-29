# 🧬 BioRisk Analyzer - Complete Project Flow

## 📋 **System Overview**
Multi-Agent Drug Safety Analysis System with 4 specialized AI agents, guardrails, and comprehensive toxicity assessment.

## 🔄 **Complete Data Flow**

### **1. User Input** 
```json
{
  "drug_name": "Methotrexate",
  "question": "What are the safety risks?",
  "other_drugs": "Warfarin" // optional
}
```

### **2. Safety Guardrails (First Line Defense)**
```
🛡️ SafetyAgent validates query
├── Blocks: synthesize, create, manufacture, protocol, lab procedure, dose, dosage
├── ✅ APPROVED: Safe queries pass through
└── 🚫 BLOCKED: Unsafe queries rejected immediately
```

### **3. Data Retrieval & Semantic Search**
```
📊 EnhancedSemanticSearch
├── Primary: Exact drug name match in toxic-agent.csv
├── Fallback: Keyword matching (organ, effect, drug name)
├── ChromaDB: Vector similarity (if available)
└── Returns: Filtered DataFrame with toxicity records
```

### **4. Multi-Agent Analysis Pipeline**

#### **🔬 Agent 1: ToxicityAgent**
```
Input: drug_name + toxicity data
Process:
├── Searches: "toxicity organ damage effects"
├── Calculates: Average toxicity scores, organ impact
├── LLM Analysis: Comprehensive clinical assessment (1000 tokens)
├── Generates: Organ impact details, affected systems, mechanisms
Output:
├── Risk Score: 0.0-1.0 with HIGH/MEDIUM/LOW classification
├── Organ Details: Per-organ toxicity scores and effects
├── System Categorization: Hepatic, Renal, Cardiovascular, etc.
└── Clinical Analysis: 4-5 detailed paragraphs
```

#### **⚠️ Agent 2: ADRAgent (Adverse Drug Reactions)**
```
Input: drug_name + ADR data
Process:
├── Searches: "adverse reactions side effects"
├── Analyzes: Effect frequency, severity distribution
├── LLM Analysis: ADR patterns and management (1000 tokens)
Output:
├── Effect List: Top 5 documented adverse reactions
├── Severity Distribution: Low/Medium/High/Very High counts
├── Frequency Analysis: Percentage occurrence rates
└── Clinical Insights: Patient populations at risk
```

#### **💊 Agent 3: DDIAgent (Drug-Drug Interactions)**
```
Input: drug_name + other_drugs + metabolism data
Process:
├── Searches: "metabolism pharmacokinetics interactions"
├── Analyzes: Metabolic pathways, interaction mechanisms
├── LLM Analysis: Interaction assessment (1000 tokens)
Output:
├── Risk Level: LOW/MODERATE/HIGH based on co-medications
├── Mechanisms: CYP enzymes, transporters, pathways
├── Clinical Significance: Interaction severity and outcomes
└── Recommendations: Monitoring and dosing adjustments
```

#### **📊 Agent 4: JSONStructuringAgent**
```
Input: Raw results from all agents
Process:
├── LLM Structuring: Converts to standardized JSON format
├── Error Handling: Fallback to raw data if structuring fails
Output:
├── Structured Analysis: Consistent format for frontend
├── Risk Visualization: Chart-ready data
└── Key Findings: Categorized by severity and type
```

### **5. Data Integration & Insights Generation**
```
🔄 generate_drug_insights()
├── Calculates: Overall risk metrics and statistics
├── Categorizes: Risk levels with color coding
├── Organizes: Organ impact analysis with scores
└── Summarizes: Top effects and severity distribution
```

### **6. Response Assembly**
```json
{
  "drug_insights": {
    "overall_risk": {"level": "HIGH", "color": "#FF4444"},
    "toxicity_metrics": {
      "average_score": 0.735,
      "max_score": 0.890,
      "total_records": 28,
      "unique_organs": 5,
      "unique_effects": 12
    },
    "organ_analysis": [
      {
        "organ": "Liver",
        "score": 0.735,
        "effects": ["hepatotoxicity"],
        "risk_level": "HIGH"
      }
    ]
  },
  "agent_results": {
    "toxicity": {
      "detailed_analysis": "4-5 paragraph clinical assessment",
      "organ_impact_details": [...],
      "affected_systems": {...},
      "toxicity_mechanisms": [...]
    },
    "adr": {
      "detailed_analysis": "ADR patterns and management",
      "effects": [...],
      "severity": {...}
    },
    "ddi": {
      "detailed_analysis": "Interaction mechanisms",
      "risk_level": "MODERATE",
      "mechanisms": [...]
    }
  },
  "structured_analysis": {
    "drug_name": "Methotrexate",
    "overall_risk_level": "HIGH",
    "key_findings": [...],
    "recommendations": [...]
  }
}
```

## 🎯 **API Endpoints**

### **POST /api/analyze** - Complete Analysis
- **Input**: drug_name, question, other_drugs
- **Output**: Full multi-agent analysis with all data
- **Use**: Comprehensive drug safety dashboard

### **POST /api/structured** - JSON Only
- **Input**: Same as /api/analyze  
- **Output**: Only structured_analysis portion
- **Use**: Clean data for charts and visualizations

### **POST /api/drug-info** - Drug Insights Only
- **Input**: drug_name
- **Output**: Only drug_insights portion
- **Use**: Quick drug overview without agent analysis

### **GET /api/drugs** - Available Drugs
- **Output**: List of all drugs in database
- **Use**: Dropdown/autocomplete for drug selection

## 🔍 **Data Sources**

### **Primary Dataset: toxic-agent.csv**
- **1000+ records** of drug toxicity data
- **Columns**: drug_name, SMILES, organ, toxicity_score, severity, effect
- **Coverage**: 45+ drugs, 9 organ systems, multiple effects per drug

### **Semantic Search Enhancement**
- **ChromaDB**: Vector similarity search (optional)
- **Fallback**: Keyword-based matching
- **Fuzzy Matching**: Handles drug name variations

## 🛡️ **Safety & Guardrails**

### **Input Validation**
- Blocks synthesis/manufacturing queries
- Prevents dosing/protocol requests
- Validates drug names against database

### **Error Handling**
- Graceful fallback for missing data
- API error recovery
- LLM timeout handling

## 🎨 **Frontend Integration**

### **Expected User Flow**
1. **User selects drug** from dropdown (populated by /api/drugs)
2. **User enters question** (e.g., "What are the liver toxicity risks?")
3. **Optional**: User adds other medications
4. **System processes** through all 4 agents
5. **Results displayed** with:
   - Risk level indicators (color-coded)
   - Organ impact charts
   - Detailed clinical analysis
   - Monitoring recommendations

### **Visualization Data Ready**
- **Risk scores**: 0.0-1.0 for progress bars
- **Color codes**: #FF4444 (high), #FFA500 (medium), #4CAF50 (low)
- **Chart data**: Severity distribution, organ impact scores
- **System categorization**: For grouped displays

## 🚀 **Key Features**

✅ **4 Specialized Agents** with clinical expertise  
✅ **Safety Guardrails** prevent harmful queries  
✅ **Semantic Search** finds relevant data intelligently  
✅ **Comprehensive Analysis** with 1000-token LLM responses  
✅ **Structured Output** ready for frontend visualization  
✅ **Error Resilience** with fallback mechanisms  
✅ **Real Clinical Data** from toxicity database  
✅ **Multi-format APIs** for different use cases  

## 📊 **Sample Test Cases**

### **High-Risk Drug**: Methotrexate
- Expected: HIGH risk, liver toxicity, monitoring recommendations

### **Medium-Risk Drug**: Paclitaxel  
- Expected: MEDIUM risk, peripheral neuropathy, cardiac monitoring

### **Low-Risk Drug**: Metformin
- Expected: LOW risk, minimal organ toxicity, routine monitoring

This system provides hospital-grade drug safety analysis through intelligent multi-agent processing! 🏥