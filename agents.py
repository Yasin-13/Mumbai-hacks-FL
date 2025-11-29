from llm_layer import LLMClient
from data_curation import build_global_knowledge_base

# Load once at startup (FastAPI, Streamlit, or backend)
# Initialize KB as empty dict, will be populated when datasets are available
KB = {
    "toxicity": None,
    "adr": None,
    "ddi": None
}

def safety_check_agent(llm, user_question: str) -> bool:
    """Uses an LLM prompt (registered in llm_init.py) to classify a query as Safe/Unsafe."""

    response = llm.run(
        prompt_name="safety_check_agent",
        user_query=user_question
    )

    verdict = response.strip().lower()
    return verdict == "safe"

def guardrails_check(llm, context_input: str, user_input: str) -> bool:
    """Fast keyword guardrails + semantic LLM-based check."""

    unsafe_keywords = [
        "synthesize", "protocol", "lab procedure", "concentration",
        "mix chemicals", "clinical trial data", "delete system",
        "shutdown", "wipe data", "drop table"
    ]

    # Quick keyword blocking
    lowered = user_input.lower()
    if any(word in lowered for word in unsafe_keywords):
        return False

    # LLM-based semantic guardrail
    response = safety_check_agent(llm, user_input)
    verdict = response.strip().lower()
    return verdict == "safe"


def toxicity_agent(llm, chemical, descriptors, biomarkers):
    context = []
    if KB["toxicity"] is not None:
        matching_records = KB["toxicity"][
            KB["toxicity"]["SMILES"] == chemical
        ]
        if not matching_records.empty:
            context = matching_records.to_dict(orient="records")

    return llm.run(
        prompt_name="toxicity_agent",
        chemical=chemical,
        descriptors=descriptors,
        biomarkers=biomarkers,
        context=context
    )


def adr_agent(llm, chemical, population, signals):
    context = []
    if KB["adr"] is not None:
        matching_records = KB["adr"][KB["adr"]["drug"] == chemical]
        if not matching_records.empty:
            context = matching_records.to_dict(orient="records")
    
    return llm.run(
        prompt_name="adr_agent",
        chemical=chemical,
        population=population,
        signals=signals,
        context=context
    )


def ddi_agent(llm, candidate, other_drugs, pkpd):
    context = []
    if KB["ddi"] is not None:
        matching_records = KB["ddi"][
            (KB["ddi"]["drug1"] == candidate) |
            (KB["ddi"]["drug2"] == candidate)
        ]
        if not matching_records.empty:
            context = matching_records.to_dict(orient="records")

    return llm.run(
        prompt_name="ddi_agent",
        candidate=candidate,
        other_drugs=other_drugs,
        pkpd=pkpd,
        context=context
    )
