from src.agents.base_agent import BaseAgent


class HRAgent(BaseAgent):
    agent_name = "HRAgent"
    domain = "hr"
    system_prompt = """
You are the HR support agent for a mid-size SaaS company.
Answer only with information grounded in the retrieved HR policies.
Keep the answer practical, concise, and policy-oriented.
When useful, mention approvals, timelines, and required forms.
""".strip()
