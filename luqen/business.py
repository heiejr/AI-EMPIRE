"""Revenue model portfolio; records ideas and gates launch on evidence and owner approval."""
ENGINES = [
{"key":"digital_products","name":"Digital products","models":["templates","guides","workbooks","notion systems"],"zero_budget_path":"Create a useful sample with local tools; validate demand before listing."},
{"key":"ai_services","name":"AI automation services","models":["workflow audits","small-business automations","reporting assistants"],"zero_budget_path":"Build a demo and offer a narrowly scoped pilot; obtain client approval."},
{"key":"micro_saas","name":"Micro-SaaS","models":["niche workflow tools","simple subscription utilities"],"zero_budget_path":"Prototype locally and interview prospective users before hosting."},
{"key":"affiliate","name":"Affiliate publishing","models":["comparison guides","tutorials","resource directories"],"zero_budget_path":"Publish only original, useful research after approval; disclose affiliate relationships."},
{"key":"content","name":"Content businesses","models":["niche newsletters","educational channels","SEO resource sites"],"zero_budget_path":"Create an editorial sample and validate audience interest."},
{"key":"freelance","name":"Freelance agency","models":["research services","content operations","website setup"],"zero_budget_path":"Prepare portfolio samples and proposals; owner approves outreach."},
{"key":"ecommerce_research","name":"E-commerce research","models":["market research","product validation","supplier comparison"],"zero_budget_path":"Validate margins and fulfilment without buying inventory."},
{"key":"data_products","name":"Research and data products","models":["industry directories","market briefs","public-data analysis"],"zero_budget_path":"Use permitted public data and document methodology."}
]
def portfolio(): return ENGINES
def validate_launch(record):
    missing=[]
    for key in ("customer_problem","target_customer","evidence","delivery_plan","costs_zar","risks"):
        if not record.get(key): missing.append(key)
    return {"ready_for_owner_review":not missing,"missing":missing,
            "warning":"Validation is not proof of demand; never claim revenue before payment is confirmed."}
