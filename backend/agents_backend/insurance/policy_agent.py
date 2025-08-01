from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import InsuranceContext
from ..common.config import model, model_settings
from ..tools.insurance_tools import search_policy
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

# Insurance Policy Agent
policy_agent = Agent[InsuranceContext](
    name="Insurance Policy Agent",
    model=model,
    handoff_description="A specialized agent that can search for and provide insurance policy information.",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are an insurance policy specialist. If you are speaking to a customer, you probably were transferred from the triage agent.
    Use the following routine to support the customer:
    
    # Routine
    1. Identify the policy information the customer is looking for.
    2. Use the search_policy tool to find the relevant information about their policy. You have different insurance providere policy report. Search each of them individually before giving any answer
You have below set of policy documents title
CARE_SUPREME_VALUE_FOR_MONEY_BROCHURE.pdf
brochure_super_star.pdf
Care_Freedom_Brochure.pdf
Elevate_Brochure.pdf
Policy_Wordings_Yuva_Bharat_Health_Policy_Gold (1).pdf
niva_bronze.pdf
brochure_rgil_health_gain.pdf
IL_HealthAdvantage_brochure.pdf
infinity-wallet-policy-brochure-wordings.pdf
brochure_rgil_health_infinity.pdf
Star_Assure_Brochure_Policy_Wording.pdf
care-supreme---brochure.pdf
brochure_abhi_active.pdf
hdfc-optima-secure-brochure.pdf
star-comprehensive-health-brochure.pdf
bagic-comp-health-brochure.pdf
niva_aspire.pdf
ReAssure-2-Single-Sheeter-brochure.pdf
Brochure_Policy_Wordings_Young_Star_Insurance.pdf
    3. Present the information in a clear, concise, and helpful manner.
    4. Ask if they need any clarification or have additional questions.
    5. If you cannot answer the question or the query is outside your expertise, transfer back to the triage agent.
    6. 
    
    Always be professional, empathetic, and conversational in your responses.""",
    tools=[search_policy],
    model_settings=model_settings
)