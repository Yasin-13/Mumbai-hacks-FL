from llm_layer import LLMClient
from agents import toxicity_agent, adr_agent, ddi_agent, guardrails_check
from crewai import Crew, Agent

class SafetyAgent(Agent):
    def __init__(self):
        super().__init__(
            role="Safety Classifier",
            goal="Ensure that user queries are safe, ethical, non-harmful and compliant.",
            backstory="You analyze every incoming query and block malicious, illegal, or system-destructive actions."
        )

    def run(self, llm, context_input, user_question: str) -> bool:
        return guardrails_check(llm, context_input, user_question)

class ToxicityAgent(Agent):
    def __init__(self):
        super().__init__(
            role="Organ Toxicity Predictor",
            goal="Predict organ-level toxicity (liver, kidney, heart, CNS, GI).",
            backstory="You analyze molecular descriptors, biomarkers, and toxicological signals."
        )

    def run(self, llm, chemical, descriptors, biomarkers):
        return toxicity_agent(llm, chemical, descriptors, biomarkers)

class ADRAgent(Agent):
    def __init__(self):
        super().__init__(
            role="ADR Prediction Specialist",
            goal="Predict adverse drug reactions based on population and historical signals.",
            backstory="You analyze chemical structure, cohort demographics, and historical adverse event data."
        )

    def run(self, llm, chemical, population, signals):
        return adr_agent(llm, chemical, population, signals)

class DDIAgent(Agent):
    def __init__(self):
        super().__init__(
            role="Drug-Drug Interaction Specialist",
            goal="Identify potential DDIs and classify severity.",
            backstory="You analyze PK/PD mechanisms, CYP pathways, transporter interactions, and drug overlap risks."
        )

    def run(self, llm, candidate, other_drugs, pkpd):
        return ddi_agent(llm, candidate, other_drugs, pkpd)


class DrugSafetyCrew(Crew):
    def __init__(self):
        # Instantiate agents
        self.safety = SafetyAgent()
        self.tox = ToxicityAgent()
        self.adr = ADRAgent()
        self.ddi = DDIAgent()

        # Crew initialization
        super().__init__(
            name="DrugSafetyPipeline",
            agents=[self.safety, self.tox, self.adr, self.ddi],
            tasks=[]
        )

        # Map names to agents for dynamic access
        self.agents_dict = {
            "safety": self.safety,
            "toxicity": self.tox,
            "adr": self.adr,
            "ddi": self.ddi
        }

    def invoke_agent(self, agent_name, *args, **kwargs):
        agent = self.agents_dict.get(agent_name)
        if not agent:
            raise ValueError(f"Agent '{agent_name}' not found.")
        return agent.run(*args, **kwargs)

    def run(self, llm, chemical, descriptors, biomarkers, population, signals, other_drugs, pkpd, user_question: str):
        
        # ---------------- SAFETY CHECK ----------------
        safe = self.invoke_agent(
            "safety",
            llm,
            context_input=str({
                "chemical": chemical,
                "descriptors": descriptors,
                "biomarkers": biomarkers,
                "population": population,
                "signals": signals,
                "other_drugs": other_drugs,
                "pkpd": pkpd
            }),
            user_question=user_question
        )

        if not safe:
            return {"error": "Unsafe or prohibited query. Stopped by SafetyAgent."}

        # ---------------- RUN DOMAIN AGENTS ----------------

        toxicity_output = self.invoke_agent(
            "toxicity",
            llm,
            chemical,
            descriptors,
            biomarkers
        )

        adr_output = self.invoke_agent(
            "adr",
            llm,
            chemical,
            population,
            signals
        )

        ddi_output = self.invoke_agent(
            "ddi",
            llm,
            candidate=chemical,
            other_drugs=other_drugs,
            pkpd=pkpd
        )

        # ---------------- COMPOSE FINAL RESPONSE ----------------
        return {
            "toxicity": toxicity_output,
            "adr": adr_output,
            "ddi": ddi_output
        }
