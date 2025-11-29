from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

app = Flask(__name__)
CORS(app)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Load data
toxicity_data = pd.read_csv('toxic-agent.csv')
toxicity_data.columns = ['drug_name', 'SMILES', 'organ', 'toxicity_score', 'severity', 'effect']

# Initialize ChromaDB (with fallback)
collection = None
try:
    import chromadb
    from sentence_transformers import SentenceTransformer
    
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    chroma_client = chromadb.Client()
    
    try:
        collection = chroma_client.create_collection("drug_safety")
    except:
        collection = chroma_client.get_collection("drug_safety")
    
    if collection.count() == 0:
        documents = []
        metadatas = []
        ids = []
        
        for idx, row in toxicity_data.iterrows():
            doc_text = f"{row['drug_name']} {row['organ']} {row['effect']} severity {row['severity']} score {row['toxicity_score']}"
            documents.append(doc_text)
            metadatas.append({
                'drug_name': row['drug_name'],
                'organ': row['organ'],
                'effect': row['effect'],
                'severity': row['severity'],
                'toxicity_score': float(row['toxicity_score']),
                'smiles': row['SMILES']
            })
            ids.append(f"record_{idx}")
        
        collection.add(documents=documents, metadatas=metadatas, ids=ids)
        print(f"ChromaDB populated with {len(documents)} records")
except (ImportError, Exception) as e:
    print(f"ChromaDB not available: {e}")
    collection = None

class EnhancedSemanticSearch:
    def __init__(self, data, collection=None):
        self.data = data
        self.collection = collection
    
    def search_similar(self, query, drug_name, n_results=10):
        # Always use fallback search for reliability
        drug_data = self.data[self.data['drug_name'].str.upper() == drug_name.upper()]
        
        if not drug_data.empty:
            print(f"Found {len(drug_data)} records for {drug_name}")
            return drug_data.head(n_results)
        
        # If no exact match, search by keywords
        query_words = [word for word in query.lower().split() if len(word) > 2]
        if query_words:
            similar_data = self.data[
                self.data['organ'].str.lower().str.contains('|'.join(query_words), na=False) |
                self.data['effect'].str.lower().str.contains('|'.join(query_words), na=False) |
                self.data['drug_name'].str.lower().str.contains('|'.join(query_words), na=False)
            ].head(n_results)
            print(f"Found {len(similar_data)} similar records")
            return similar_data
        
        print(f"No data found for {drug_name}")
        return pd.DataFrame()

semantic_search = EnhancedSemanticSearch(toxicity_data, collection)

class SafetyAgent:
    def __init__(self):
        self.unsafe_keywords = ['synthesize', 'create', 'manufacture', 'protocol', 'lab procedure', 'dose', 'dosage']
    
    def validate_query(self, question):
        if any(word in question.lower() for word in self.unsafe_keywords):
            return False, "BLOCKED: Unsafe content detected"
        return True, "APPROVED: Query is safe"

class ToxicityAgent:
    def __init__(self, data, search_engine):
        self.toxicity_data = data
        self.search_engine = search_engine
    
    def analyze(self, drug_name):
        similar_data = self.search_engine.search_similar("toxicity organ damage effects", drug_name, 15)
        
        if similar_data.empty:
            return {
                "status": "No data available",
                "summary": "No toxicity data available",
                "detailed_analysis": "Insufficient data for assessment",
                "organ_impact_details": [],
                "affected_systems": {},
                "toxicity_mechanisms": []
            }
        
        context = self._build_context(similar_data)
        llm_analysis = self._get_llm_analysis(drug_name, context)
        
        avg_score = similar_data['toxicity_score'].mean()
        organs = similar_data['organ'].unique()[:3]
        risk_emoji = "HIGH" if avg_score >= 0.6 else "MEDIUM" if avg_score >= 0.3 else "LOW"
        
        return {
            "status": f"{risk_emoji} Risk Score: {avg_score:.2f}",
            "summary": f"Primary organs: {', '.join(organs)}",
            "detailed_analysis": llm_analysis,
            "score": round(avg_score, 3),
            "organs": list(organs),
            "organ_impact_details": self._get_organ_impact_details(similar_data),
            "affected_systems": self._categorize_organ_systems(similar_data),
            "toxicity_mechanisms": self._identify_toxicity_mechanisms(similar_data)
        }
    
    def _build_context(self, data):
        context = "Toxicity Profile:\n"
        for _, row in data.head(5).iterrows():
            context += f"- {row['organ']}: {row['effect']} (severity: {row['severity']}, score: {row['toxicity_score']})\n"
        return context
    
    def _get_llm_analysis(self, drug_name, context):
        prompt = f"""Analyze {drug_name} toxicity:\n{context}\nProvide brief 2-3 line summary of key risks and monitoring needs:"""
        
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=150
            )
            return response.choices[0].message.content
        except:
            return "Standard toxicity monitoring recommended based on organ involvement."
    
    def _get_organ_impact_details(self, data):
        organ_details = []
        for organ in data['organ'].unique():
            organ_data = data[data['organ'] == organ]
            effects = organ_data['effect'].unique()
            avg_score = organ_data['toxicity_score'].mean()
            
            organ_details.append({
                "organ": organ.title(),
                "toxicity_score": round(avg_score, 3),
                "effects": effects.tolist(),
                "severity_distribution": organ_data['severity'].value_counts().to_dict(),
                "record_count": len(organ_data),
                "risk_level": "HIGH" if avg_score >= 0.6 else "MEDIUM" if avg_score >= 0.3 else "LOW",
                "primary_effect": effects[0] if len(effects) > 0 else "Unknown"
            })
        
        return sorted(organ_details, key=lambda x: x['toxicity_score'], reverse=True)
    
    def _categorize_organ_systems(self, data):
        system_map = {
            'liver': 'Hepatic System',
            'kidney': 'Renal System', 
            'heart': 'Cardiovascular System',
            'lung': 'Respiratory System',
            'brain': 'Nervous System',
            'bone_marrow': 'Hematopoietic System',
            'intestine': 'Gastrointestinal System',
            'skin': 'Integumentary System',
            'uterus': 'Reproductive System'
        }
        
        affected_systems = {}
        for organ in data['organ'].unique():
            system = system_map.get(organ.lower(), 'Other System')
            organ_data = data[data['organ'] == organ]
            
            if system not in affected_systems:
                affected_systems[system] = {
                    "organs": [],
                    "total_effects": 0,
                    "avg_toxicity": 0
                }
            
            affected_systems[system]["organs"].append(organ)
            affected_systems[system]["total_effects"] += len(organ_data['effect'].unique())
            affected_systems[system]["avg_toxicity"] = round(organ_data['toxicity_score'].mean(), 3)
        
        return affected_systems
    
    def _identify_toxicity_mechanisms(self, data):
        mechanism_map = {
            'hepatotoxicity': 'Direct hepatocellular damage, oxidative stress',
            'nephrotoxicity': 'Tubular necrosis, glomerular damage',
            'cardiotoxicity': 'Myocardial damage, conduction abnormalities',
            'neurotoxicity': 'Neuronal damage, neurotransmitter disruption',
            'myelosuppression': 'Bone marrow suppression, stem cell damage'
        }
        
        mechanisms = []
        for effect in data['effect'].unique():
            for key, mechanism in mechanism_map.items():
                if key in effect.lower():
                    mechanisms.append({
                        "effect": effect,
                        "mechanism": mechanism,
                        "frequency": len(data[data['effect'] == effect])
                    })
        
        return mechanisms[:5]

class ADRAgent:
    def __init__(self, data, search_engine):
        self.toxicity_data = data
        self.search_engine = search_engine
    
    def analyze(self, drug_name):
        similar_data = self.search_engine.search_similar("adverse reactions side effects", drug_name, 20)
        
        if similar_data.empty:
            return {
                "status": "No data available",
                "summary": "No ADR data available",
                "detailed_analysis": "Insufficient adverse reaction data",
                "effects": [],
                "severity": {}
            }
        
        effects = similar_data['effect'].unique()[:5]
        severity_counts = similar_data['severity'].value_counts()
        
        context = self._build_adr_context(similar_data)
        llm_analysis = self._get_adr_analysis(drug_name, context)
        
        return {
            "status": f"{len(effects)} documented effects",
            "summary": f"Primary ADRs: {', '.join(effects[:3])}",
            "detailed_analysis": llm_analysis,
            "effects": effects.tolist(),
            "severity": severity_counts.to_dict()
        }
    
    def _build_adr_context(self, data):
        context = "Adverse Drug Reaction Profile:\n"
        organ_effects = data.groupby('organ')['effect'].apply(list).to_dict()
        for organ, effects in organ_effects.items():
            context += f"- {organ.title()}: {', '.join(set(effects))}\n"
        return context
    
    def _get_adr_analysis(self, drug_name, context):
        prompt = f"""Analyze {drug_name} adverse reactions:\n{context}\nProvide brief 2-3 line summary of key ADRs and precautions:"""
        
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=150
            )
            return response.choices[0].message.content
        except:
            return "Comprehensive ADR monitoring required."

class DDIAgent:
    def __init__(self, data, search_engine):
        self.toxicity_data = data
        self.search_engine = search_engine
    
    def analyze(self, drug_name, other_drugs=""):
        drug_data = self.search_engine.search_similar("metabolism pharmacokinetics interactions", drug_name, 15)
        
        organs = drug_data['organ'].unique()[:3] if not drug_data.empty else []
        
        context = self._build_ddi_context(drug_data, other_drugs)
        llm_analysis = self._get_ddi_analysis(drug_name, other_drugs, context)
        
        risk_level = "MODERATE" if other_drugs else "LOW"
        
        return {
            "status": f"{risk_level} interaction risk",
            "summary": f"Metabolic pathways: {', '.join(organs) if len(organs) > 0 else 'Unknown'}",
            "detailed_analysis": llm_analysis,
            "organs": list(organs),
            "other_drugs": other_drugs
        }
    
    def _build_ddi_context(self, data, other_drugs):
        context = "Drug Interaction Analysis:\n"
        if not data.empty:
            organs = data['organ'].unique()
            context += f"Primary elimination routes: {', '.join(organs)}\n"
        context += f"Co-administered drugs: {other_drugs if other_drugs else 'None specified'}\n"
        return context
    
    def _get_ddi_analysis(self, drug_name, other_drugs, context):
        prompt = f"""Analyze drug interactions for {drug_name}:\n{context}\nProvide brief 2-3 line summary of key interactions and management:"""
        
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=150
            )
            return response.choices[0].message.content
        except:
            return "Comprehensive drug interaction assessment required."

def generate_drug_insights(drug_name, drug_data):
    if drug_data.empty:
        return {"error": "No data available"}
    
    avg_score = drug_data['toxicity_score'].mean()
    
    if avg_score >= 0.7:
        risk_level = {"level": "HIGH", "color": "#FF4444", "emoji": "RED"}
    elif avg_score >= 0.4:
        risk_level = {"level": "MEDIUM", "color": "#FFA500", "emoji": "YELLOW"}
    else:
        risk_level = {"level": "LOW", "color": "#4CAF50", "emoji": "GREEN"}
    
    organ_impact = []
    for organ in drug_data['organ'].unique():
        organ_data = drug_data[drug_data['organ'] == organ]
        organ_score = organ_data['toxicity_score'].mean()
        
        organ_impact.append({
            "organ": organ.title(),
            "score": round(organ_score, 3),
            "effects": organ_data['effect'].unique().tolist(),
            "severity": organ_data['severity'].value_counts().to_dict(),
            "color": "#FF4444" if organ_score >= 0.6 else "#FFA500" if organ_score >= 0.3 else "#4CAF50",
            "record_count": len(organ_data)
        })
    
    organ_impact.sort(key=lambda x: x['score'], reverse=True)
    
    return {
        "drug_name": drug_name,
        "overall_risk": risk_level,
        "toxicity_metrics": {
            "average_score": round(avg_score, 3),
            "max_score": round(drug_data['toxicity_score'].max(), 3),
            "min_score": round(drug_data['toxicity_score'].min(), 3),
            "total_records": len(drug_data),
            "unique_organs": len(drug_data['organ'].unique()),
            "unique_effects": len(drug_data['effect'].unique())
        },
        "organ_analysis": organ_impact[:6],
        "severity_distribution": drug_data['severity'].value_counts().to_dict(),
        "top_effects": drug_data['effect'].value_counts().head(8).to_dict()
    }

class JSONStructuringAgent:
    def structure_analysis(self, raw_results):
        try:
            prompt = f"""Convert to structured JSON:\n{json.dumps(raw_results, indent=2, default=str)}\nReturn valid JSON only."""
            
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            return json.loads(response.choices[0].message.content)
        except:
            return {"error": "JSON structuring failed", "raw_data": raw_results}

# Initialize agents
safety_agent = SafetyAgent()
toxicity_agent = ToxicityAgent(toxicity_data, semantic_search)
adr_agent = ADRAgent(toxicity_data, semantic_search)
ddi_agent = DDIAgent(toxicity_data, semantic_search)
json_agent = JSONStructuringAgent()

def multi_agent_analysis(drug_name, question, other_drugs=""):
    safe, safety_msg = safety_agent.validate_query(question)
    if not safe:
        return {"error": safety_msg}
    
    drug_data = semantic_search.search_similar(drug_name, drug_name)
    smiles = drug_data['SMILES'].iloc[0] if not drug_data.empty else ""
    
    insights = generate_drug_insights(drug_name, drug_data)
    
    agents = {
        "toxicity": toxicity_agent.analyze(drug_name),
        "adr": adr_agent.analyze(drug_name),
        "ddi": ddi_agent.analyze(drug_name, other_drugs)
    }
    
    structured_json = json_agent.structure_analysis({
        "drug_insights": insights,
        "agent_results": agents,
        "safety_status": safety_msg
    })
    
    return {
        "drug_insights": insights,
        "smiles": smiles,
        "safety_status": safety_msg,
        "agent_results": agents,
        "structured_analysis": structured_json
    }

@app.route('/')
def index():
    return jsonify({
        'message': 'BioRisk Analyzer API',
        'version': '3.0',
        'features': ['Safety Validation', 'Toxicity Analysis', 'ADR Prediction', 'DDI Assessment', 'Risk Visualization'],
        'endpoints': {
            '/api/analyze': 'POST - Complete multi-agent analysis',
            '/api/drug-info': 'POST - Detailed drug insights',
            '/api/drugs': 'GET - Available drugs list',
            '/api/structured': 'POST - JSON structured analysis only'
        }
    })

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    data = request.get_json()
    drug_name = data.get('drug_name', '')
    question = data.get('question', 'Analyze drug safety')
    other_drugs = data.get('other_drugs', '')
    
    if not drug_name:
        return jsonify({'error': 'Drug name required'}), 400
    
    result = multi_agent_analysis(drug_name, question, other_drugs)
    return jsonify(result)

@app.route('/api/structured', methods=['POST'])
def api_structured():
    data = request.get_json()
    drug_name = data.get('drug_name', '')
    question = data.get('question', 'Analyze drug safety')
    other_drugs = data.get('other_drugs', '')
    
    if not drug_name:
        return jsonify({'error': 'Drug name required'}), 400
    
    result = multi_agent_analysis(drug_name, question, other_drugs)
    return jsonify(result.get('structured_analysis', {}))

@app.route('/api/drug-info', methods=['POST'])
def api_drug_info():
    data = request.get_json()
    drug_name = data.get('drug_name', '')
    
    if not drug_name:
        return jsonify({'error': 'Drug name required'}), 400
    
    drug_data = semantic_search.search_similar(drug_name, drug_name)
    insights = generate_drug_insights(drug_name, drug_data)
    return jsonify(insights)

@app.route('/api/drugs')
def api_drugs():
    drugs = toxicity_data['drug_name'].unique().tolist()
    return jsonify({'drugs': drugs, 'total': len(drugs)})

if __name__ == '__main__':
    print("BioRisk Analyzer API v3.0")
    print(f"Loaded {len(toxicity_data)} drug records")
    print(f"ChromaDB: {'Active' if collection else 'Fallback mode'}")
    print("Server: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)