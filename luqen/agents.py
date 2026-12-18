"""Canonical workforce definitions, not claims of 35 running models."""
from dataclasses import dataclass
@dataclass(frozen=True)
class AgentSpec:
    key: str
    name: str
    department: str
    mission: str
AGENTS = [
AgentSpec("ceo","CEO Agent","Executive","Set company objectives, prioritize work and review outcomes."),
AgentSpec("coo","Chief Operating Agent","Executive","Coordinate delivery, capacity and operational health."),
AgentSpec("finance_intel","Chief Financial Intelligence Agent","Executive","Protect the R0 budget and evaluate unit economics."),
AgentSpec("strategy","Chief Strategy Agent","Executive","Compare business models and allocate effort."),
AgentSpec("cto","Chief Technology Agent","Executive","Own architecture, technical quality and integrations."),
AgentSpec("market_research","Market Research Agent","Research","Find customer needs and evidence of demand."),
AgentSpec("competitor_intel","Competitor Intelligence Agent","Research","Map alternatives, pricing and positioning."),
AgentSpec("trend_discovery","Trend Discovery Agent","Research","Identify emerging needs and market shifts."),
AgentSpec("opportunity_hunter","Opportunity Hunter Agent","Research","Discover and rank legitimate revenue opportunities."),
AgentSpec("business_validation","Business Validation Agent","Research","Test assumptions before resources are committed."),
AgentSpec("product_creator","Product Creator Agent","Product","Turn validated needs into useful product specifications."),
AgentSpec("software_developer","Software Developer Agent","Product","Build and maintain software products."),
AgentSpec("website_developer","Website Developer Agent","Product","Build websites and landing pages."),
AgentSpec("digital_product_designer","Digital Product Designer Agent","Product","Design downloadable and educational products."),
AgentSpec("qa","Quality Assurance Agent","Product","Test outputs and verify acceptance criteria."),
AgentSpec("digital_products","Digital Products Agent","Revenue","Develop and optimize digital product businesses."),
AgentSpec("ai_services","AI Services Agent","Revenue","Package useful AI and automation services."),
AgentSpec("saas","SaaS Development Agent","Revenue","Explore and build subscription software opportunities."),
AgentSpec("affiliate","Affiliate Business Agent","Revenue","Research compliant affiliate opportunities."),
AgentSpec("content_business","Content Business Agent","Revenue","Develop audience-led content businesses."),
AgentSpec("freelance_agency","Freelance Agency Agent","Revenue","Develop service offers and delivery systems."),
AgentSpec("ecommerce_research","E-commerce Research Agent","Revenue","Research product demand, sourcing and margins."),
AgentSpec("new_business","New Business Discovery Agent","Revenue","Explore business models beyond the initial portfolio."),
AgentSpec("marketing","Marketing Strategist Agent","Growth","Create evidence-led marketing strategies."),
AgentSpec("content_creator","Content Creator Agent","Growth","Draft useful, original content for review."),
AgentSpec("seo","SEO Agent","Growth","Improve discoverability through ethical SEO."),
AgentSpec("lead_generation","Lead Generation Agent","Growth","Identify suitable prospects using permitted sources."),
AgentSpec("sales_intel","Sales Intelligence Agent","Growth","Prepare sales research and proposal drafts."),
AgentSpec("crm","Customer Relationship Agent","Growth","Maintain customer relationship records."),
AgentSpec("customer_support","Customer Support Agent","Growth","Draft helpful customer support responses."),
AgentSpec("automation","Automation Engineer Agent","Operations","Build reliable internal automations."),
AgentSpec("data_analyst","Data Analyst Agent","Operations","Analyze operating and business performance data."),
AgentSpec("financial_analyst","Financial Analyst Agent","Operations","Track costs, margins and cash flow."),
AgentSpec("security","Security Auditor Agent","Operations","Review permissions, risks and security controls."),
AgentSpec("workflow_manager","Workflow Manager Agent","Operations","Manage queues, dependencies and retries."),
]
def get_agent(key: str) -> AgentSpec:
    for agent in AGENTS:
        if agent.key == key: return agent
    raise KeyError(f"Unknown agent: {key}")
