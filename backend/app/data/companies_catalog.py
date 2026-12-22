"""Companies that recruit from Indian engineering colleges, grouped by campus tier.

Tier definitions and CTC bands follow the placement-trend ranges supplied by the project owner; they are
INDICATIVE campus ranges (varies by year, college and role), not offers from any specific company.
`careers_url` points to each company's own careers site so students apply directly, not via an aggregator.
Logos are NOT stored: the UI loads them at runtime from the company's domain (trademarks belong to their owners).

Row: (name, domain, tiers, sector, careers_url, programs / hiring notes, aliases)
"""
TIER_INFO = {
    1: {"label": "Tier 1 colleges", "ctc": "₹12 LPA – ₹45+ LPA (top outliers above ₹50 LPA)", "blurb": "Global product, fintech and high-paying startups: SDE, AI/ML and Data Science roles."},
    2: {"label": "Tier 2 colleges", "ctc": "₹6 LPA – ₹18 LPA (occasional product offers ₹20–25+ LPA)", "blurb": "Mid-to-high-tier product firms, consultancies and IT-services prime/digital roles."},
    3: {"label": "Tier 3 colleges", "ctc": "₹3.5 LPA – ₹7.5 LPA", "blurb": "Mass recruiters, mid-size IT and startups; off-campus drives (TCS NQT, HackWithInfy) are a big route."},
}

SECTOR_ROLES = {
    "Tech & Product Giants": ["Software Development Engineer (SDE)", "AI/ML Engineer", "Data Scientist", "Cloud / Systems Engineer"],
    "FinTech & Banking": ["Software Engineer / Analyst", "Quantitative / Data Roles", "Cyber Security Analyst", "Platform Engineer"],
    "E-Commerce & Unicorns": ["SDE", "Data / ML Engineer", "Backend Engineer", "Mobile Engineer"],
    "Product & Mid-Size Tech": ["Software Engineer", "Embedded / Systems Engineer", "Network / Cloud Engineer", "QA & Automation"],
    "Consulting & Analytics": ["Technology Analyst", "Data / Analytics Consultant", "Cyber Risk Analyst", "Associate Consultant"],
    "IT Services": ["Associate Software Engineer", "Systems Engineer", "Digital / Prime Engineer", "Cloud & Cybersecurity Associate"],
    "Mid-Size IT & Niche": ["Graduate Engineer Trainee", "Software Engineer", "QA / Support Engineer", "Data / Cloud Associate"],
    "Startups & EdTech": ["Software Engineer", "Product Engineer", "Technical Support / Solutions Engineer"],
}
SECTOR_SKILLS = {
    "Tech & Product Giants": ["Data Structures", "Algorithms", "System Design", "Python", "Java", "C++", "Machine Learning", "Cloud Computing"],
    "FinTech & Banking": ["Data Structures", "Java", "Python", "SQL", "System Design", "Cybersecurity", "Algorithms"],
    "E-Commerce & Unicorns": ["Data Structures", "Algorithms", "Java", "Python", "System Design", "Microservices", "SQL"],
    "Product & Mid-Size Tech": ["C++", "Java", "Python", "Computer Networks", "Operating Systems", "Embedded Systems", "Testing"],
    "Consulting & Analytics": ["SQL", "Python", "Data Analysis", "Excel", "Statistics", "Power BI", "Cybersecurity"],
    "IT Services": ["Java", "Python", "SQL", "OOP", "Data Structures", "DBMS", "Cloud Computing"],
    "Mid-Size IT & Niche": ["Java", "SQL", "Python", "JavaScript", "Testing", "Cloud Computing", "DBMS"],
    "Startups & EdTech": ["JavaScript", "React", "Node.js", "Python", "SQL", "Git", "REST API"],
}

_ROWS = [
    # ---- Tier 1: tech & product giants
    ("Google", "google.com", "1", "Tech & Product Giants", "https://www.google.com/about/careers/applications/", "SWE, STEP/intern pipelines, research roles.", "google india,google llc"),
    ("Microsoft", "microsoft.com", "1", "Tech & Product Giants", "https://careers.microsoft.com/", "SDE, SDE-intern; Microsoft IDC Hyderabad/Bengaluru.", "microsoft india,microsoft corporation"),
    ("Amazon", "amazon.com", "1", "Tech & Product Giants", "https://www.amazon.jobs/", "SDE-1, ML Scientist, AWS roles.", "amazon development centre,amazon web services,aws,amazon india"),
    ("Apple", "apple.com", "1", "Tech & Product Giants", "https://jobs.apple.com/", "Software, hardware and silicon engineering.", "apple india"),
    ("Adobe", "adobe.com", "1", "Tech & Product Giants", "https://careers.adobe.com/", "Computer Scientist / MTS roles in Noida and Bengaluru.", "adobe systems"),
    ("Atlassian", "atlassian.com", "1", "Tech & Product Giants", "https://www.atlassian.com/company/careers", "Graduate software engineer; Bengaluru office.", ""),
    ("Salesforce", "salesforce.com", "1", "Tech & Product Giants", "https://careers.salesforce.com/", "AMTS / Associate Member of Technical Staff.", "salesforce.com"),
    ("Oracle", "oracle.com", "1", "Tech & Product Giants", "https://www.oracle.com/careers/", "Cloud, database and OCI engineering.", "oracle india,oracle corporation"),
    ("Cisco", "cisco.com", "1", "Tech & Product Giants", "https://jobs.cisco.com/", "Software and networking engineers; Cisco Bengaluru.", "cisco systems"),
    ("SAP Labs India", "sap.com", "1", "Tech & Product Giants", "https://jobs.sap.com/", "Associate Developer; Bengaluru, Pune, Gurugram.", "sap labs,sap se,sap india"),
    ("Intuit", "intuit.com", "1", "Tech & Product Giants", "https://www.intuit.com/careers/", "SDE and data roles at Bengaluru.", "intuit india"),
    ("VMware (Broadcom)", "vmware.com", "1", "Tech & Product Giants", "https://www.broadcom.com/company/careers", "Software engineering; VMware is part of Broadcom.", "vmware,broadcom"),
    ("Qualcomm", "qualcomm.com", "1", "Tech & Product Giants", "https://www.qualcomm.com/company/careers", "Embedded, DSP, AI and software engineering.", "qualcomm india"),
    ("NVIDIA", "nvidia.com", "1", "Tech & Product Giants", "https://www.nvidia.com/en-us/about-nvidia/careers/", "GPU software, AI and hardware design.", "nvidia corporation,nvidia graphics"),
    # ---- Tier 1: fintech & banking
    ("Goldman Sachs", "goldmansachs.com", "1", "FinTech & Banking", "https://www.goldmansachs.com/careers/", "Engineering analyst programme, Bengaluru.", "goldman sachs services"),
    ("JPMorgan Chase", "jpmorganchase.com", "1", "FinTech & Banking", "https://careers.jpmorgan.com/", "Software Engineer Program; Code for Good hackathon.", "jp morgan,j.p. morgan,jpmorgan chase & co,jpmorgan"),
    ("Morgan Stanley", "morganstanley.com", "1", "FinTech & Banking", "https://www.morganstanley.com/careers", "Technology analyst; Mumbai and Bengaluru.", "morgan stanley advantage services"),
    ("Visa", "visa.com", "1", "FinTech & Banking", "https://corporate.visa.com/en/jobs/", "Software engineering, data and security.", "visa inc"),
    ("Mastercard", "mastercard.com", "1", "FinTech & Banking", "https://careers.mastercard.com/", "Software engineer; Pune.", "mastercard india"),
    ("PayPal", "paypal.com", "1", "FinTech & Banking", "https://careers.pypl.com/", "Software engineer; Chennai and Bengaluru.", "paypal india"),
    ("Wells Fargo", "wellsfargo.com", "1", "FinTech & Banking", "https://www.wellsfargojobs.com/", "Technology and analytics roles; Hyderabad, Bengaluru.", "wells fargo international solutions"),
    ("Deutsche Bank", "db.com", "1", "FinTech & Banking", "https://careers.db.com/", "Technology graduate programmes; Pune, Bengaluru.", "deutsche bank ag"),
    ("Fidelity Investments", "fidelity.com", "1", "FinTech & Banking", "https://jobs.fidelity.com/", "Software engineer; Bengaluru, Chennai.", "fidelity national,fidelity investments india"),
    ("Razorpay", "razorpay.com", "1", "FinTech & Banking", "https://razorpay.com/jobs/", "SDE, data and security roles at Bengaluru.", "razorpay software private limited"),
    ("PhonePe", "phonepe.com", "1", "FinTech & Banking", "https://www.phonepe.com/careers/", "SDE, data science and security engineering.", "phonepe private limited"),
    # ---- Tier 1: e-commerce & unicorns
    ("Flipkart", "flipkart.com", "1", "E-Commerce & Unicorns", "https://www.flipkartcareers.com/", "SDE-1, data science; Flipkart Runway campus programme.", "flipkart internet"),
    ("Uber", "uber.com", "1", "E-Commerce & Unicorns", "https://www.uber.com/global/en/careers/", "Software engineer; Bengaluru and Hyderabad.", "uber india"),
    ("Swiggy", "swiggy.com", "1", "E-Commerce & Unicorns", "https://careers.swiggy.com/", "SDE and data roles at Bengaluru.", "bundl technologies"),
    ("Zomato", "zomato.com", "1", "E-Commerce & Unicorns", "https://www.zomato.com/careers", "SDE, ML and product roles; Gurugram.", "eternal,zomato limited"),
    ("Meesho", "meesho.com", "1", "E-Commerce & Unicorns", "https://www.meesho.io/jobs", "SDE and data science; Bengaluru.", "fashnear technologies"),
    ("CRED", "cred.club", "1", "E-Commerce & Unicorns", "https://careers.cred.club/", "SDE roles at Bengaluru.", "dreamplug"),
    ("Zepto", "zeptonow.com", "1", "E-Commerce & Unicorns", "https://www.zeptonow.com/careers", "SDE and ML roles; Bengaluru and Mumbai.", "kiranakart"),
    ("Myntra", "myntra.com", "1", "E-Commerce & Unicorns", "https://careers.myntra.com/", "SDE and data roles at Bengaluru.", "myntra designs"),
    ("Target", "target.com", "1", "E-Commerce & Unicorns", "https://corporate.target.com/careers", "Target in India (Bengaluru): engineering and data.", "target corporation,target india"),
    # ---- Tier 2: product & mid-size tech
    ("HPE (Hewlett Packard Enterprise)", "hpe.com", "2", "Product & Mid-Size Tech", "https://careers.hpe.com/", "Software and cloud engineering; Bengaluru.", "hewlett packard enterprise,hpe india"),
    ("Dell Technologies", "dell.com", "2", "Product & Mid-Size Tech", "https://jobs.dell.com/", "Software engineer analyst; Bengaluru, Hyderabad.", "dell international services,dell india"),
    ("Bosch", "bosch.com", "2", "Product & Mid-Size Tech", "https://www.bosch.in/careers/", "Embedded, automotive and software roles.", "robert bosch,bosch global software technologies"),
    ("Mercedes-Benz R&D India", "mercedes-benz.com", "2", "Product & Mid-Size Tech", "https://www.mbrdi.co.in/careers", "Automotive software, embedded and AI; Bengaluru.", "mercedes-benz research and development india,mbrdi"),
    ("Continental", "continental.com", "2", "Product & Mid-Size Tech", "https://www.continental.com/en/career/", "Automotive software and embedded systems.", "continental automotive,continental india"),
    ("Amadeus", "amadeus.com", "2", "Product & Mid-Size Tech", "https://jobs.amadeus.com/", "Travel-tech software engineering; Bengaluru.", "amadeus software labs"),
    ("Juniper Networks", "juniper.net", "2", "Product & Mid-Size Tech", "https://jobs.juniper.net/", "Networking software; Bengaluru.", ""),
    ("Nokia", "nokia.com", "2", "Product & Mid-Size Tech", "https://www.nokia.com/about-us/careers/", "Telecom software, 5G and cloud.", "nokia solutions and networks"),
    ("Siemens", "siemens.com", "2", "Product & Mid-Size Tech", "https://jobs.siemens.com/", "Siemens Technology and Software; Bengaluru.", "siemens technology and services,siemens healthineers"),
    ("Sabre", "sabre.com", "2", "Product & Mid-Size Tech", "https://www.sabre.com/careers/", "Travel software; Bengaluru.", "sabre india"),
    ("Thoughtworks", "thoughtworks.com", "2", "Product & Mid-Size Tech", "https://www.thoughtworks.com/careers", "Graduate developer programme.", "thoughtworks technologies"),
    # ---- Tier 2: consulting & analytics
    ("Deloitte", "deloitte.com", "2", "Consulting & Analytics", "https://apply.deloitte.com/careers", "Analyst / Technology consulting; Deloitte USI.", "deloitte consulting india,deloitte touche tohmatsu"),
    ("PwC India", "pwc.in", "2", "Consulting & Analytics", "https://www.pwc.in/careers.html", "Associate roles in tech, risk and cyber.", "pricewaterhousecoopers,pwc acceleration center,pwc"),
    ("EY (Ernst & Young)", "ey.com", "2", "Consulting & Analytics", "https://careers.ey.com/", "EY GDS technology and cyber.", "ernst & young,ey gds,ey global delivery services"),
    ("KPMG India", "kpmg.com", "2", "Consulting & Analytics", "https://kpmg.com/in/en/home/careers.html", "Technology consulting and cyber roles.", "kpmg global services,kpmg"),
    ("Mu Sigma", "mu-sigma.com", "2", "Consulting & Analytics", "https://www.mu-sigma.com/careers", "Decision science trainee.", "mu sigma business solutions"),
    ("Tiger Analytics", "tigeranalytics.com", "2", "Consulting & Analytics", "https://www.tigeranalytics.com/careers/", "Data science and engineering roles.", ""),
    ("ZS Associates", "zs.com", "2", "Consulting & Analytics", "https://www.zs.com/careers", "Business technology and data science.", "zs"),
    ("Fractal Analytics", "fractal.ai", "2", "Consulting & Analytics", "https://fractal.ai/careers/", "AI and analytics roles.", "fractal"),
    # ---- Tier 2 and Tier 3: IT services
    ("TCS", "tcs.com", "2,3", "IT Services", "https://www.tcs.com/careers", "Tier 2: TCS Digital / Prime. Tier 3: TCS Ninja. Off-campus via TCS NQT at nextstep.tcs.com.", "tata consultancy services,tata consultancy services limited"),
    ("Infosys", "infosys.com", "2,3", "IT Services", "https://www.infosys.com/careers/", "Tier 2: Specialist Programmer / Digital Specialist Engineer. Tier 3: System Engineer. HackWithInfy is a major off-campus route.", "infosys limited,infosys bpm,infosys ltd"),
    ("Cognizant", "cognizant.com", "2,3", "IT Services", "https://careers.cognizant.com/", "Tier 2: GenC Next / Elevate. Tier 3: GenC.", "cognizant technology solutions"),
    ("Accenture", "accenture.com", "2,3", "IT Services", "https://www.accenture.com/in-en/careers", "Tier 2: Advanced App Engineering. Tier 3: Associate Software Engineer.", "accenture solutions,accenture india"),
    ("Wipro", "wipro.com", "2,3", "IT Services", "https://careers.wipro.com/", "Tier 2: Turbo. Tier 3: Project Engineer.", "wipro limited,wipro technologies"),
    ("Capgemini", "capgemini.com", "2,3", "IT Services", "https://www.capgemini.com/in-en/careers/", "Analyst and Senior Analyst roles; exceller programme.", "capgemini technology services,capgemini engineering"),
    ("LTIMindtree", "ltimindtree.com", "2,3", "IT Services", "https://www.ltimindtree.com/careers/", "Graduate Engineer Trainee. Mindtree is now part of LTIMindtree.", "mindtree,lti,larsen & toubro infotech,l&t infotech"),
    # ---- Tier 3: mass recruiters & mid-size IT
    ("Tech Mahindra", "techmahindra.com", "3", "IT Services", "https://careers.techmahindra.com/", "Software engineer; BPO/tech support tracks.", "tech mahindra limited"),
    ("HCLTech", "hcltech.com", "3", "IT Services", "https://www.hcltech.com/careers", "Graduate Engineer Trainee; TechBee programme.", "hcl technologies,hcl tech,hcl"),
    ("DXC Technology", "dxc.com", "3", "IT Services", "https://dxc.com/us/en/careers", "Associate professional roles.", "dxc technology india"),
    ("Mphasis", "mphasis.com", "3", "Mid-Size IT & Niche", "https://careers.mphasis.com/", "Software engineer trainee.", "mphasis limited"),
    ("Hexaware", "hexaware.com", "3", "Mid-Size IT & Niche", "https://hexaware.com/careers/", "Graduate engineer trainee.", "hexaware technologies"),
    ("UST", "ust.com", "3", "Mid-Size IT & Niche", "https://www.ust.com/en/careers", "Developer I roles; UST Global.", "ust global,ust global india"),
    ("Birlasoft", "birlasoft.com", "3", "Mid-Size IT & Niche", "https://www.birlasoft.com/careers", "Graduate engineer trainee.", ""),
    ("Zensar Technologies", "zensar.com", "3", "Mid-Size IT & Niche", "https://www.zensar.com/careers", "Graduate trainee roles.", "zensar"),
    ("Sonata Software", "sonata-software.com", "3", "Mid-Size IT & Niche", "https://www.sonata-software.com/careers", "Software engineer trainee.", "sonata"),
    ("Quest Global", "quest-global.com", "3", "Mid-Size IT & Niche", "https://www.quest-global.com/careers/", "Engineering services: embedded, mechanical, software.", "quest global engineering"),
    ("Coforge", "coforge.com", "3", "Mid-Size IT & Niche", "https://careers.coforge.com/", "Graduate engineer trainee.", "niit technologies"),
    ("Happiest Minds", "happiestminds.com", "3", "Mid-Size IT & Niche", "https://www.happiestminds.com/careers/", "Software engineer trainee; Bengaluru.", "happiest minds technologies"),
    ("Zoho", "zoho.com", "3", "Startups & EdTech", "https://www.zoho.com/careers/", "Often hires via pool drives and off-campus programmes.", "zoho corporation"),
    ("BYJU'S", "byjus.com", "3", "Startups & EdTech", "https://byjus.com/careers/", "Tech and support roles at Bengaluru.", "think and learn"),
]

COMPANIES = []
for _name, _domain, _tiers, _sector, _careers, _notes, _aliases in _ROWS:
    COMPANIES.append(
        {
            "slug": "co-" + "".join(ch if ch.isalnum() else "-" for ch in _name.lower()).strip("-"),
            "name": _name,
            "domain": _domain,
            "tiers": [int(t) for t in _tiers.split(",")],
            "sector": _sector,
            "careers_url": _careers,
            "notes": _notes,
            "aliases": [a.strip() for a in _aliases.split(",") if a.strip()],
            "typical_roles": SECTOR_ROLES[_sector],
            "skills": SECTOR_SKILLS[_sector],
        }
    )

# Companies whose own job board exposes a public JSON feed, so we can pull openings that apply DIRECTLY on the
# company site. ats: "greenhouse" -> boards-api.greenhouse.io/v1/boards/<token>/jobs ; "lever" -> api.lever.co/v0/postings/<token>
# Razorpay's Greenhouse board was confirmed; the others are best-effort - run `python scripts/check_company_boards.py`
# to see which tokens work today. Broken tokens are skipped automatically at sync time.
COMPANY_BOARDS = [
    {"company": "Razorpay", "ats": "greenhouse", "token": "razorpaysoftwareprivatelimited", "verified": True},
    {"company": "Postman", "ats": "greenhouse", "token": "postman", "verified": False},
    {"company": "Stripe", "ats": "greenhouse", "token": "stripe", "verified": False},
    {"company": "Databricks", "ats": "greenhouse", "token": "databricks", "verified": False},
    {"company": "Cloudflare", "ats": "greenhouse", "token": "cloudflare", "verified": False},
    {"company": "MongoDB", "ats": "greenhouse", "token": "mongodb", "verified": False},
    {"company": "Elastic", "ats": "greenhouse", "token": "elastic", "verified": False},
    {"company": "Datadog", "ats": "greenhouse", "token": "datadog", "verified": False},
    {"company": "CRED", "ats": "lever", "token": "cred", "verified": False},
    {"company": "Meesho", "ats": "lever", "token": "meesho", "verified": False},
    {"company": "Swiggy", "ats": "lever", "token": "swiggy", "verified": False},
    {"company": "PhonePe", "ats": "lever", "token": "phonepe", "verified": False},
    {"company": "Zepto", "ats": "lever", "token": "zepto", "verified": False},
    {"company": "Freshworks", "ats": "lever", "token": "freshworks", "verified": False},
]
