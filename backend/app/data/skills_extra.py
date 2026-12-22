"""Extra skills (cybersecurity, cloud, data, mobile, GenAI ...) merged into the main taxonomy by catalog.py,
plus an alias table so 'ReactJS', 'Postgres', 'scikit learn' etc. all resolve to one canonical skill name.

Avoid one-letter / common-word skills ('C', 'R', 'Go'): they create false positives in resumes and job posts.
"""

_BY_CATEGORY = {
    "Programming Languages": [
        "C", "C#", "Golang", "Rust", "Kotlin", "Swift", "PHP", "Ruby", "Scala", "Dart", "R Programming", "Bash",
        "PowerShell", "Solidity", "MATLAB", "Assembly", "Verilog", "VHDL", "Perl", "Lua", "Julia",
    ],
    "Backend & APIs": [
        "Spring Boot", "ASP.NET", ".NET", "Laravel", "Microservices", "gRPC", "WebSockets", "Socket.IO", "OAuth",
        "JWT", "Kafka", "RabbitMQ", "Celery", "Nginx", "API Design", "Serverless",
    ],
    "Frontend & UI": [
        "Angular", "Vue.js", "Svelte", "Redux", "Bootstrap", "SASS", "Webpack", "Vite", "jQuery", "Accessibility",
        "Responsive Design", "WebAssembly", "Three.js",
    ],
    "Databases": [
        "SQLite", "Oracle Database", "Cassandra", "DynamoDB", "Elasticsearch", "Neo4j", "Firebase", "Supabase",
        "Snowflake", "BigQuery", "Database Design", "NoSQL",
    ],
    "AI/ML & NLP": [
        "Reinforcement Learning", "Transformers", "Hugging Face", "XGBoost", "Keras", "Time Series", "Recommender Systems",
        "Feature Engineering", "Model Deployment", "MLOps", "MLflow", "Linear Algebra", "Probability", "Data Mining",
        "Speech Recognition", "Generative Models", "YOLO", "Image Processing",
    ],
    "Generative AI & Agents": [
        "Prompt Engineering", "RAG", "Vector Databases", "AI Agents", "LlamaIndex", "LangGraph", "Fine-tuning",
        "OpenAI API", "Claude API", "Claude Code", "Gemini API", "MCP", "Model Context Protocol", "Google Antigravity",
        "Cursor", "GitHub Copilot", "Agentic Workflows", "AI Safety", "LLM Evaluation", "Pinecone", "ChromaDB",
    ],
    "Data & Analytics": [
        "Excel", "Power BI", "Tableau", "Data Analysis", "Data Visualization", "Matplotlib", "Seaborn", "ETL",
        "Data Engineering", "Apache Spark", "Hadoop", "Airflow", "dbt", "Databricks", "Data Warehousing",
        "Business Intelligence", "A/B Testing", "Looker", "Jupyter",
    ],
    "DevOps & Cloud": [
        "Terraform", "Ansible", "Jenkins", "GitHub Actions", "GitLab CI", "Helm", "Prometheus", "Grafana", "Cloud Computing",
        "Infrastructure as Code", "DevOps", "SRE", "Site Reliability", "Shell Scripting", "Cloudflare", "Vercel", "Heroku",
        "OpenShift", "ArgoCD", "Observability", "Cost Optimization", "AWS Lambda", "EC2", "S3", "IAM", "VPC",
    ],
    "Cybersecurity": [
        "Cybersecurity", "Network Security", "Ethical Hacking", "Penetration Testing", "Web Application Security", "OWASP Top 10",
        "Cryptography", "Malware Analysis", "Digital Forensics", "Incident Response", "SIEM", "Splunk", "SOC Operations",
        "Threat Hunting", "Threat Intelligence", "Vulnerability Assessment", "Burp Suite", "Metasploit", "Nmap", "Wireshark",
        "Kali Linux", "Reverse Engineering", "Cloud Security", "Application Security", "DevSecOps", "IAM Security",
        "Zero Trust", "Firewalls", "IDS/IPS", "Risk Management", "Compliance", "ISO 27001", "NIST", "MITRE ATT&CK", "Bug Bounty",
        "Active Directory", "Endpoint Security", "EDR", "Security Auditing", "Secure Coding", "SQL Injection", "XSS", "CTF",
        "Social Engineering", "Mobile Security", "Wireless Security", "AI Security", "GRC", "Identity Management",
        "PKI", "Linux Hardening", "Windows Internals", "Cyber Law", "Privacy & Data Protection",
    ],
    "Networking": [
        "Computer Networks", "TCP/IP", "DNS", "HTTP", "Routing & Switching", "CCNA", "Network Administration", "VPN",
        "Load Balancing", "Packet Analysis", "SDN", "5G", "Network Automation",
    ],
    "Mobile Development": [
        "Android", "iOS", "Flutter", "React Native", "Jetpack Compose", "SwiftUI", "Xcode", "Android Studio", "Mobile App Development",
    ],
    "Embedded & IoT": [
        "Embedded Systems", "Arduino", "Raspberry Pi", "IoT", "RTOS", "FreeRTOS", "Microcontrollers", "ESP32", "PCB Design",
        "Robotics", "ROS", "Embedded C", "CAN Bus", "Edge Computing", "FPGA",
    ],
    "Blockchain & Web3": ["Blockchain", "Ethereum", "Smart Contracts", "Web3", "Hyperledger"],
    "Game Development & Graphics": ["Unity", "Unreal Engine", "Game Development", "OpenGL", "Computer Graphics", "Blender"],
    "Quality & Testing": [
        "Selenium", "Playwright", "Cypress", "JUnit", "Postman", "Manual Testing", "Test Automation", "Performance Testing",
        "JMeter", "Quality Assurance", "TestNG", "Appium", "BDD",
    ],
    "Design & Product": [
        "Figma", "UI/UX Design", "User Research", "Product Management", "Agile", "Scrum", "Jira", "Technical Writing",
        "Wireframing", "Design Systems",
    ],
    "CS Fundamentals": [
        "Operating Systems", "Computer Architecture", "DBMS", "Compilers", "Design Patterns", "Concurrency", "Distributed Systems",
        "Competitive Programming", "Discrete Mathematics", "Code Review", "Clean Code", "Debugging", "Software Engineering",
        "SDLC", "Dynamic Programming", "Graph Algorithms", "Low Level Design", "High Level Design",
    ],
    "Enterprise Platforms": ["Salesforce", "SAP", "ServiceNow", "UiPath", "RPA", "Power Automate", "Apex", "ABAP"],
    "Emerging Tech": ["Quantum Computing", "AR/VR", "Digital Twin", "Bioinformatics", "GIS", "Geospatial Analysis"],
}

EXTRA_SKILL_CATEGORIES = {skill: cat for cat, skills in _BY_CATEGORY.items() for skill in skills}

# (regex, canonical, case_sensitive). Regex matched with letter/digit guards by skill_normalizer.
SKILL_ALIASES = [
    (r"react\.?js|react js", "React", False), (r"node\.?js|node js", "Node.js", False), (r"next\.?js", "Next.js", False),
    (r"vue(?:\.?js)?", "Vue.js", False), (r"angular(?:js)?", "Angular", False), (r"express(?:\.?js)?", "Express", False),
    (r"postgres(?:ql)?", "PostgreSQL", False), (r"mongo ?db", "MongoDB", False), (r"my ?sql", "MySQL", False),
    (r"k8s", "Kubernetes", False), (r"scikit[- ]?learn|sklearn", "Scikit-learn", False),
    (r"ML", "Machine Learning", True), (r"machine[- ]learning", "Machine Learning", False),
    (r"deep[- ]learning|neural networks?", "Deep Learning", False),
    (r"generative ai|gen ?ai|large language models?|llms?", "LLM", False),
    (r"natural language processing", "NLP", False), (r"retrieval[- ]augmented generation", "RAG", False),
    (r"restful(?: apis?)?|rest apis?", "REST API", False), (r"amazon web services", "AWS", False),
    (r"google cloud(?: platform)?", "GCP", False), (r"microsoft azure", "Azure", False),
    (r"dsa|data structures?(?: and algorithms?)?|data structures? & algorithms?", "Data Structures", False),
    (r"tailwind(?: css)?", "Tailwind CSS", False), (r"ci\s*/\s*cd|cicd", "CI/CD", False),
    (r"golang", "Golang", False), (r"py ?torch", "PyTorch", False), (r"tensor ?flow", "TensorFlow", False),
    (r"open ?cv", "OpenCV", False), (r"unit test(?:ing|s)?|test automation", "Testing", False),
    (r"object[- ]oriented(?: programming)?", "OOP", False), (r"js", "JavaScript", True),
    (r"cyber ?security|information security|infosec", "Cybersecurity", False),
    (r"pen[- ]?test(?:ing)?|pentest(?:ing)?", "Penetration Testing", False),
    (r"ethical hack(?:ing|er)", "Ethical Hacking", False), (r"owasp(?: top ?10)?", "OWASP Top 10", False),
    (r"security operations center|soc analyst", "SOC Operations", False), (r"vapt", "Vulnerability Assessment", False),
    (r"kali(?: linux)?", "Kali Linux", False), (r"burp(?: ?suite)?", "Burp Suite", False),
    (r"att&ck", "MITRE ATT&CK", False), (r"infrastructure[- ]as[- ]code|iac", "Infrastructure as Code", False),
    (r"github actions", "GitHub Actions", False), (r"power ?bi", "Power BI", False),
    (r"claude code", "Claude Code", False), (r"anthropic api|claude api", "Claude API", False),
    (r"antigravity", "Google Antigravity", False), (r"copilot", "GitHub Copilot", False),
    (r"model context protocol", "MCP", False), (r"vector (?:db|database)s?", "Vector Databases", False),
    (r"ai agents?|agentic ai", "AI Agents", False), (r"prompt engineering", "Prompt Engineering", False),
    (r"ui\s*/\s*ux|ux design|ui design", "UI/UX Design", False), (r"spring ?boot", "Spring Boot", False),
    (r"dot ?net", ".NET", False), (r"c sharp", "C#", False), (r"data viz(?:ualization|ualisation)?", "Data Visualization", False),
    (r"apache spark|pyspark", "Apache Spark", False), (r"ios development|swift ?ui", "iOS", False),
    (r"react ?native", "React Native", False), (r"computer networks?|networking", "Computer Networks", False),
    (r"os concepts|operating systems?", "Operating Systems", False), (r"rdbms|dbms", "DBMS", False),
    (r"sql injection|sqli", "SQL Injection", False), (r"cross[- ]site scripting", "XSS", False),
    (r"capture the flag", "CTF", False), (r"red team(?:ing)?|blue team(?:ing)?", "Cybersecurity", False),
]
