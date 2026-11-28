from sqlalchemy.orm import Session

from app.models.career import CareerCategory, CareerProfile, Skill
from app.models.roadmap import LearningResource


CATEGORIES_SEED = [
    {
        "slug": "software-ai",
        "name": "Software & AI Engineering",
        "description": "Building software systems, web/mobile applications, cloud platforms, and applied machine learning.",
        "display_order": 1,
    },
    {
        "slug": "data-analytics",
        "name": "Data Science & Analytics",
        "description": "Turning structured and unstructured data into insights, dashboards, and statistical models.",
        "display_order": 2,
    },
    {
        "slug": "engineering-hardware",
        "name": "Engineering & Infrastructure",
        "description": "Electrical, civil, mechanical, telecommunications, and industrial systems engineering.",
        "display_order": 3,
    },
    {
        "slug": "business-finance",
        "name": "Business, Finance & Product",
        "description": "Product management, financial analysis, accounting, supply chain, and entrepreneurship.",
        "display_order": 4,
    },
    {
        "slug": "healthcare-sciences",
        "name": "Healthcare & Life Sciences",
        "description": "Medicine, pharmacy, public health, biotechnology, and laboratory research pathways.",
        "display_order": 5,
    },
    {
        "slug": "creative-design",
        "name": "UI/UX Design & Digital Media",
        "description": "Product design, user research, interaction design, and technical communication.",
        "display_order": 6,
    },
]


CAREERS_SEED = [
    {
        "slug": "software-engineer",
        "category_slug": "software-ai",
        "title": "Software Engineer",
        "pathway_type": "technical",
        "summary": "Designs, builds, tests, and maintains software applications, backend APIs, and distributed web services.",
        "typical_responsibilities": [
            "Write clean, maintainable application and API code",
            "Design relational databases and system integrations",
            "Write automated tests and participate in code reviews",
            "Debug performance bottlenecks and production defects",
        ],
        "education_levels": ["HSC", "Diploma", "Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "Strong foundation in logic, mathematics, and problem-solving (SSC/HSC Science or Diploma in CST helpful, though self-taught/non-CS pathways also exist)",
            "B.Sc. in CSE/SWE/CS or Diploma in Computer Science & Technology (common in Bangladesh tech hiring, though portfolio skills carry heavy weight)",
        ],
        "bangladesh_pathways": [
            "HSC (Science) -> B.Sc. in CSE/SWE/IT at public or private university (BUET, DU, SUST, KUET, BRACU, NSU, IUB, etc.)",
            "SSC -> 4-year Diploma in Computer Science & Technology (Polytechnic Institute) -> Junior Developer / B.Sc. via DUET",
            "Any undergraduate degree + intensive project portfolio, GitHub contributions, and internship",
        ],
        "international_pathways": [
            "Bachelor's in Computer Science / Software Engineering -> Junior SWE roles or M.Sc. specialization",
            "Remote software engineering roles after strong open-source and production portfolio experience",
        ],
        "core_skills": [
            "Python", "TypeScript", "SQL", "Git & Version Control",
            "Data Structures & Algorithms", "REST API Design", "Automated Testing",
        ],
        "recommended_projects": [
            "Full-stack task or student portal with authentication and PostgreSQL/SQLite",
            "REST API backend with automated unit and integration tests",
            "Open-source bug fix or documentation improvement on GitHub",
        ],
        "relevant_certifications": [
            "freeCodeCamp Responsive Web Design & JavaScript Algorithms",
            "AWS Certified Cloud Practitioner (optional cloud foundation)",
        ],
        "career_progression": [
            "Intern / Trainee Developer",
            "Junior Software Engineer",
            "Software Engineer / Mid-level Engineer",
            "Senior Engineer / Tech Lead / Engineering Manager",
        ],
        "challenges_and_considerations": [
            "Entry-level competition is high; a strong project portfolio is essential alongside grades",
            "Technology stacks evolve rapidly, requiring continuous self-learning",
        ],
        "interest_tags": ["coding", "problem solving", "building apps", "technology", "mathematics"],
    },
    {
        "slug": "data-analyst",
        "category_slug": "data-analytics",
        "title": "Data Analyst & BI Specialist",
        "pathway_type": "technical",
        "summary": "Collects, cleans, analyzes, and visualizes business or research data to support evidence-based decisions.",
        "typical_responsibilities": [
            "Query databases with SQL and clean messy datasets",
            "Build clear dashboards and KPI reports for stakeholders",
            "Run exploratory statistical analysis to explain trends",
            "Document data definitions and quality checks",
        ],
        "education_levels": ["HSC", "Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "Comfort with quantitative reasoning, spreadsheets, and statistics",
            "Undergraduate background in Statistics, Economics, CSE, BBA, Mathematics, or related quantitative fields",
        ],
        "bangladesh_pathways": [
            "HSC (Science or Business Studies) -> B.Sc./BBA in Statistics, Economics, MIS, or CSE",
            "Data analytics projects using Bangladesh public datasets (BBS, agricultural, or e-commerce datasets)",
        ],
        "international_pathways": [
            "Bachelor's in Statistics/Economics/CS -> Business Intelligence or Analytics roles",
            "M.Sc. in Business Analytics or Data Science",
        ],
        "core_skills": [
            "SQL", "Spreadsheets (Excel/Sheets)", "Python", "Data Visualization",
            "Statistics & Probability", "Data Cleaning", "Communication",
        ],
        "recommended_projects": [
            "Interactive sales or education trend dashboard with documented findings",
            "SQL exploratory analysis case study on a public dataset",
        ],
        "relevant_certifications": [
            "Google Data Analytics Professional Certificate (check Coursera for financial aid availability)",
            "Microsoft Power BI Data Analyst Associate",
        ],
        "career_progression": [
            "Analytics Intern",
            "Junior Data Analyst",
            "Data Analyst / BI Developer",
            "Senior Analyst / Analytics Manager / Data Scientist",
        ],
        "challenges_and_considerations": [
            "Requires strong domain communication, not just chart-making",
            "Clean data is rare; patience with data validation is critical",
        ],
        "interest_tags": ["data", "statistics", "mathematics", "business", "research"],
    },
    {
        "slug": "ai-ml-engineer",
        "category_slug": "software-ai",
        "title": "Applied AI / Machine Learning Engineer",
        "pathway_type": "technical",
        "summary": "Integrates machine learning models, LLM pipelines, and evaluation workflows into real software products.",
        "typical_responsibilities": [
            "Prepare datasets and evaluate model accuracy and reliability",
            "Build retrieval, classification, or LLM application backends",
            "Monitor latency, cost, safety guardrails, and output quality",
        ],
        "education_levels": ["Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "Solid mathematics (linear algebra, probability, calculus) and strong Python programming",
            "B.Sc. in CSE/CS/EEE/Statistics or equivalent practical engineering experience",
        ],
        "bangladesh_pathways": [
            "HSC (Science) -> B.Sc. in CSE/EEE/Applied Statistics -> ML research thesis or applied AI engineering internships",
            "Build grounded LLM or computer vision projects with rigorous evaluation suites",
        ],
        "international_pathways": [
            "B.Sc. -> M.Sc./Ph.D. in Machine Learning or Artificial Intelligence",
            "Applied AI Engineer roles at global software teams",
        ],
        "core_skills": [
            "Python", "Linear Algebra & Calculus", "Statistics & Probability",
            "Machine Learning Fundamentals", "REST API Design", "Evaluation & Testing",
        ],
        "recommended_projects": [
            "Document Q&A system with citations and hallucination evaluation tests",
            "Tabular prediction or classification model with error analysis report",
        ],
        "relevant_certifications": [
            "DeepLearning.AI Machine Learning Specialization",
        ],
        "career_progression": [
            "Software/ML Intern",
            "Junior ML / Applied AI Engineer",
            "Machine Learning Engineer",
            "Senior AI Architect / Research Engineer",
        ],
        "challenges_and_considerations": [
            "Usually requires strong software engineering fundamentals first",
            "Avoid treating prompt-writing alone as ML engineering",
        ],
        "interest_tags": ["artificial intelligence", "mathematics", "coding", "research", "technology"],
    },
    {
        "slug": "electrical-electronics-engineer",
        "category_slug": "engineering-hardware",
        "title": "Electrical & Electronics Engineer (EEE)",
        "pathway_type": "professional",
        "summary": "Designs, tests, and maintains electrical power systems, embedded hardware, telecommunications, and industrial automation.",
        "typical_responsibilities": [
            "Design and simulate electrical circuits, power distribution, or embedded systems",
            "Test hardware prototypes and ensure safety compliance",
            "Maintain industrial automation, telecom, or power grid equipment",
        ],
        "education_levels": ["HSC", "Diploma", "Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "HSC (Science) with strong Physics and Higher Mathematics, or Diploma in Electrical/Electronics Engineering",
            "B.Sc. in EEE / ECE for engineering officer roles in Bangladesh power, telecom, or semiconductor sectors",
        ],
        "bangladesh_pathways": [
            "HSC (Science) -> B.Sc. in EEE -> Power sector (BPDB/DESCO/PGCB), Telecom, or VLSI/Embedded firms in Dhaka",
            "SSC -> 4-year Diploma in Electrical/Electronics Engineering -> Sub-Assistant Engineer or B.Sc. at DUET",
        ],
        "international_pathways": [
            "B.Sc. in EEE -> M.Sc. in Embedded Systems, VLSI, or Power Engineering abroad",
        ],
        "core_skills": [
            "Circuit Analysis", "Embedded C / Microcontrollers", "Mathematics & Physics",
            "PCB & Simulation Tools", "Technical Documentation", "Safety Standards",
        ],
        "recommended_projects": [
            "Microcontroller-based sensor monitoring prototype with documented schematic",
            "Power consumption or solar MPPT simulation study",
        ],
        "relevant_certifications": [
            "IEB (Institution of Engineers, Bangladesh) membership pathway after accredited B.Sc.",
        ],
        "career_progression": [
            "Graduate Engineer Trainee",
            "Assistant Engineer",
            "Senior Electrical / Embedded Engineer",
            "Lead Systems Engineer",
        ],
        "challenges_and_considerations": [
            "Accredited degree (e.g., IEB-recognized) matters significantly for public engineering jobs in Bangladesh",
        ],
        "interest_tags": ["physics", "electronics", "hardware", "engineering", "robotics"],
    },
    {
        "slug": "product-manager",
        "category_slug": "business-finance",
        "title": "Product Manager",
        "pathway_type": "professional",
        "summary": "Aligns user needs, business strategy, design, and engineering to define and ship useful products.",
        "typical_responsibilities": [
            "Conduct user interviews and analyze product usage patterns",
            "Write clear product requirements and prioritize roadmaps",
            "Collaborate with engineers, designers, and stakeholders",
        ],
        "education_levels": ["Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "Undergraduate degree in BBA, CSE, Engineering, Economics, or related fields",
            "Demonstrated ability to break down ambiguous user problems and communicate clearly",
        ],
        "bangladesh_pathways": [
            "BBA / B.Sc. in CSE -> Product Intern / Associate Product Manager / Business Analyst in fintech or tech startups",
            "Transition from Software Engineering, UI/UX Design, or Operations after leading product features",
        ],
        "international_pathways": [
            "Associate Product Manager programs or MBA -> Product Management",
        ],
        "core_skills": [
            "User Research", "Product Strategy", "Data Literacy & SQL",
            "Communication", "Wireframing", "Prioritization",
        ],
        "recommended_projects": [
            "Product tear-down & redesign case study of a local Bangladesh app (e.g., transit, education, fintech)",
            "MVP specification and user-testing report for a campus problem",
        ],
        "relevant_certifications": [
            "Agile / Scrum Fundamentals (helpful for workflow understanding, not mandatory)",
        ],
        "career_progression": [
            "Product Intern / Business Analyst",
            "Associate Product Manager (APM)",
            "Product Manager",
            "Senior PM / Head of Product",
        ],
        "challenges_and_considerations": [
            "Few pure fresh-graduate APM openings in Bangladesh; many PMs start in QA, Business Analysis, Design, or Engineering",
        ],
        "interest_tags": ["leadership", "business", "technology", "design", "communication"],
    },
    {
        "slug": "financial-analyst-acca",
        "category_slug": "business-finance",
        "title": "Financial Analyst / Chartered Accounting Pathway",
        "pathway_type": "professional",
        "summary": "Evaluates financial statements, investment risks, corporate budgets, and regulatory compliance.",
        "typical_responsibilities": [
            "Build financial models and cash-flow forecasts",
            "Analyze balance sheets, income statements, and market risks",
            "Prepare audit, tax, or investment memos",
        ],
        "education_levels": ["HSC", "Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "HSC (Business Studies or Science with Mathematics) -> BBA/BBS/B.Com in Finance or Accounting",
            "Professional credentials such as CA (ICAB), ACCA, CMA (ICMAB), or CFA depending on track",
        ],
        "bangladesh_pathways": [
            "HSC -> BBA in Finance/Accounting (DU IBA/FBS, NSU, BRACU, etc.) -> Corporate Finance / Banking",
            "HSC or Undergraduate -> ICAB Chartered Accountancy articleship or ACCA / ICMAB track",
        ],
        "international_pathways": [
            "ACCA global qualification or CFA Charterholder pathway in investment and corporate finance",
        ],
        "core_skills": [
            "Accounting Principles", "Financial Modeling", "Spreadsheets (Excel/Sheets)",
            "Business Communication", "Regulatory & Tax Awareness", "Statistics & Probability",
        ],
        "recommended_projects": [
            "3-statement financial model and valuation case study of a listed DSE company",
        ],
        "relevant_certifications": [
            "ICAB (CA), ACCA, ICMAB, or CFA Level I (verify official body fees & entry rules)",
        ],
        "career_progression": [
            "Audit / Finance Trainee",
            "Junior Financial Analyst",
            "Financial Analyst / Senior Associate",
            "Finance Manager / CFO",
        ],
        "challenges_and_considerations": [
            "Professional accounting exams require multi-year disciplined study alongside articleship",
        ],
        "interest_tags": ["finance", "accounting", "business", "economics", "mathematics"],
    },
    {
        "slug": "ui-ux-designer",
        "category_slug": "creative-design",
        "title": "UI/UX & Product Designer",
        "pathway_type": "creative",
        "summary": "Designs intuitive digital interfaces, user flows, accessibility standards, and design systems.",
        "typical_responsibilities": [
            "Run usability tests and synthesize user pain points",
            "Create wireframes, interactive prototypes, and design systems",
            "Collaborate closely with frontend developers on implementation",
        ],
        "education_levels": ["HSC", "Diploma", "Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "Portfolio of real problem-solving case studies matters more than specific degree titles",
            "Background in Design, Fine Arts, CSE, Architecture, or self-directed portfolio building",
        ],
        "bangladesh_pathways": [
            "Any HSC/Undergraduate stream + strong Figma portfolio + local/remote product design internships",
        ],
        "international_pathways": [
            "Remote Product Design roles or Master's in Human-Computer Interaction (HCI)",
        ],
        "core_skills": [
            "User Research", "Wireframing", "Figma & Prototyping",
            "Visual Hierarchy & Typography", "Accessibility", "Communication",
        ],
        "recommended_projects": [
            "End-to-end UX case study solving a student or healthcare workflow problem with usability testing notes",
        ],
        "relevant_certifications": [
            "Google UX Design Certificate (check official Coursera page for aid options)",
        ],
        "career_progression": [
            "Design Intern",
            "Junior UI/UX Designer",
            "Product Designer",
            "Senior / Lead Product Designer",
        ],
        "challenges_and_considerations": [
            "Must focus on usability and problem-solving, not purely visual dribbble-style mockups",
        ],
        "interest_tags": ["design", "creativity", "psychology", "technology", "art"],
    },
    {
        "slug": "public-health-biotech",
        "category_slug": "healthcare-sciences",
        "title": "Public Health & Biomedical Research Specialist",
        "pathway_type": "academic",
        "summary": "Investigates disease prevention, epidemiology, health systems, and laboratory life-science research.",
        "typical_responsibilities": [
            "Design community health surveys or laboratory experiments",
            "Analyze epidemiological or clinical data responsibly",
            "Draft evidence-based health policy or research reports",
        ],
        "education_levels": ["HSC", "Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "HSC (Science with Biology and Chemistry)",
            "B.Sc. in Biochemistry, Microbiology, Pharmacy, Genetic Engineering, MBBS, or MPH",
        ],
        "bangladesh_pathways": [
            "HSC (Science - Biology) -> B.Sc. in Microbiology/Biochemistry/Biotech/Pharmacy or MBBS -> MPH/Research at icddr,b, IEDCR, or universities",
        ],
        "international_pathways": [
            "B.Sc. -> M.Sc./MPH/Ph.D. in Public Health, Epidemiology, or Biomedical Sciences",
        ],
        "core_skills": [
            "Biology & Chemistry Foundations", "Statistics & Probability",
            "Research Methodology", "Academic Writing", "Data Visualization",
        ],
        "recommended_projects": [
            "Literature review and secondary data brief on a public health topic in South Asia",
        ],
        "relevant_certifications": [
            "Good Clinical Practice (GCP) or research ethics training",
        ],
        "career_progression": [
            "Research Assistant",
            "Research Officer / Epidemiologist",
            "Public Health Specialist / Principal Investigator",
        ],
        "challenges_and_considerations": [
            "Usually requires postgraduate specialization (M.Sc. or MPH) for independent research roles",
        ],
        "interest_tags": ["biology", "medicine", "healthcare", "research", "helping people"],
    },
    {
        "slug": "tech-entrepreneurship",
        "category_slug": "business-finance",
        "title": "Digital Product Founder / Small Business Builder",
        "pathway_type": "entrepreneurship",
        "summary": "Identifies real local or global market problems and builds sustainable digital or service businesses.",
        "typical_responsibilities": [
            "Validate customer problems before building full solutions",
            "Manage product delivery, pricing, customer support, and cash flow",
            "Iterate based on real user retention and revenue feedback",
        ],
        "education_levels": ["SSC", "HSC", "Diploma", "Undergraduate", "Postgraduate"],
        "required_qualifications": [
            "No single mandatory degree; practical domain knowledge, financial discipline, and customer empathy are essential",
        ],
        "bangladesh_pathways": [
            "Start lean side-projects or freelance agency services while studying; validate with paying local users",
            "Participate in university incubators (e.g., Startup Bangladesh, university innovation hubs) without neglecting core financial sustainability",
        ],
        "international_pathways": [
            "Bootstrapped SaaS, digital agency, or cross-border software services",
        ],
        "core_skills": [
            "User Research", "Financial Modeling", "Communication",
            "Product Strategy", "Problem Solving",
        ],
        "recommended_projects": [
            "Launch a small micro-service or local tool and document 10 real user interviews and unit economics",
        ],
        "relevant_certifications": [],
        "career_progression": [
            "Freelancer / Side-Project Builder",
            "Early-Stage Founder",
            "Small Business Owner / Startup Founder",
        ],
        "challenges_and_considerations": [
            "High financial risk; building an employable core skill first provides vital safety",
        ],
        "interest_tags": ["entrepreneurship", "business", "leadership", "problem solving", "innovation"],
    },
]


LEARNING_RESOURCES_SEED = [
    {
        "title": "Official Python Tutorial & Documentation",
        "provider": "Python Software Foundation",
        "resource_type": "documentation",
        "url": "https://docs.python.org/3/tutorial/",
        "skill_tags": ["Python"],
        "career_slugs": ["software-engineer", "data-analyst", "ai-ml-engineer"],
        "cost_note": "Free official documentation",
        "description": "Authoritative introduction to Python syntax, data structures, and standard library.",
    },
    {
        "title": "MDN Web Docs — Learn Web Development",
        "provider": "Mozilla",
        "resource_type": "documentation",
        "url": "https://developer.mozilla.org/en-US/docs/Learn",
        "skill_tags": ["TypeScript", "REST API Design", "Accessibility"],
        "career_slugs": ["software-engineer", "ui-ux-designer"],
        "cost_note": "Free official documentation",
        "description": "Structured web standards curriculum covering HTML, CSS, JavaScript, and accessibility.",
    },
    {
        "title": "FastAPI Official User Guide",
        "provider": "FastAPI",
        "resource_type": "documentation",
        "url": "https://fastapi.tiangolo.com/tutorial/",
        "skill_tags": ["Python", "REST API Design", "SQL"],
        "career_slugs": ["software-engineer", "ai-ml-engineer"],
        "cost_note": "Free official documentation",
        "description": "Step-by-step guide to building typed REST APIs with Pydantic and Python.",
    },
    {
        "title": "Khan Academy — Statistics & Probability",
        "provider": "Khan Academy",
        "resource_type": "course",
        "url": "https://www.khanacademy.org/math/statistics-probability",
        "skill_tags": ["Statistics & Probability", "Linear Algebra & Calculus"],
        "career_slugs": ["data-analyst", "ai-ml-engineer", "financial-analyst-acca", "public-health-biotech"],
        "cost_note": "Free educational platform",
        "description": "Foundational probability, distributions, hypothesis testing, and regression.",
    },
    {
        "title": "PostgreSQL Official Tutorial",
        "provider": "PostgreSQL Global Development Group",
        "resource_type": "documentation",
        "url": "https://www.postgresql.org/docs/current/tutorial.html",
        "skill_tags": ["SQL"],
        "career_slugs": ["software-engineer", "data-analyst"],
        "cost_note": "Free official documentation",
        "description": "Core relational SQL querying, joins, aggregations, and schema design.",
    },
    {
        "title": "MIT OpenCourseWare — Introduction to Computer Science & Programming in Python",
        "provider": "MIT OpenCourseWare",
        "resource_type": "course",
        "url": "https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/",
        "skill_tags": ["Python", "Data Structures & Algorithms"],
        "career_slugs": ["software-engineer", "ai-ml-engineer"],
        "cost_note": "Free open courseware",
        "description": "University-level introduction to computational thinking and problem solving.",
    },
    {
        "title": "Figma Learn — Design Basics",
        "provider": "Figma",
        "resource_type": "documentation",
        "url": "https://help.figma.com/hc/en-us/categories/360002051613",
        "skill_tags": ["Figma & Prototyping", "Wireframing", "Visual Hierarchy & Typography"],
        "career_slugs": ["ui-ux-designer", "product-manager"],
        "cost_note": "Check Figma website for current free/student plan terms",
        "description": "Official tutorials on components, auto-layout, and interactive prototyping.",
    },
]


def seed_career_catalog(db: Session) -> None:
    """Idempotently seed categories, career profiles, skills, and curated resources."""
    cat_map: dict[str, CareerCategory] = {}
    for cat_data in CATEGORIES_SEED:
        existing = db.query(CareerCategory).filter(CareerCategory.slug == cat_data["slug"]).first()
        if not existing:
            existing = CareerCategory(**cat_data)
            db.add(existing)
            db.flush()
        cat_map[cat_data["slug"]] = existing

    seen_skills: set[str] = set()
    for c_data in CAREERS_SEED:
        slug = c_data["slug"]
        cat = cat_map.get(c_data["category_slug"])
        existing = db.query(CareerProfile).filter(CareerProfile.slug == slug).first()
        if not existing:
            payload = {k: v for k, v in c_data.items() if k != "category_slug"}
            existing = CareerProfile(category_id=cat.id if cat else None, **payload)
            db.add(existing)

        for skill_name in c_data["core_skills"]:
            skill_slug = skill_name.lower().replace("&", "and").replace("/", "-").replace(" ", "-")
            if skill_slug not in seen_skills:
                seen_skills.add(skill_slug)
                if not db.query(Skill).filter(Skill.slug == skill_slug).first():
                    db.add(Skill(name=skill_name, slug=skill_slug, category=c_data["category_slug"]))

    for res_data in LEARNING_RESOURCES_SEED:
        if not db.query(LearningResource).filter(LearningResource.title == res_data["title"]).first():
            db.add(LearningResource(**res_data))

    db.commit()
