"""Big learning-resource catalog: docs, video courses/channels, interactive labs, certifications.

Only official / long-lived landing pages are used (no scraped deep links that rot). Run
`python scripts/check_links.py` to re-verify every URL on your own machine - sites do move.

Row: (title, type, level, cost, provider, url, "skills,comma,separated", description)
Types: Video Course | Video Channel | Course | Certification | Documentation | Interactive Practice | Roadmap | Book | Lab / CTF | Tool
"""
import hashlib
import re

_D = {}


def _add(subject, rows):
    _D.setdefault(subject, []).extend(rows)


_add("Python", [
    ("Official Python Tutorial", "Documentation", "Beginner", "Free", "docs.python.org", "https://docs.python.org/3/tutorial/", "Python,OOP", "The canonical, always-current introduction to Python."),
    ("CS50's Introduction to Programming with Python", "Video Course", "Beginner", "Free (paid certificate)", "Harvard CS50", "https://cs50.harvard.edu/python/", "Python,Debugging,Testing", "Harvard's beginner Python course with problem sets."),
    ("Python for Everybody", "Video Course", "Beginner", "Free", "py4e.com (Univ. of Michigan)", "https://www.py4e.com/", "Python,SQL", "Dr. Chuck's classic course incl. web data and databases."),
    ("Automate the Boring Stuff with Python", "Book", "Beginner", "Free", "Al Sweigart", "https://automatetheboringstuff.com/", "Python,Bash", "Practical scripting for files, web and spreadsheets."),
    ("Real Python Tutorials", "Documentation", "Intermediate", "Freemium", "realpython.com", "https://realpython.com/", "Python,Testing,Django", "In-depth, well-edited Python articles and learning paths."),
    ("Kaggle Learn: Python", "Interactive Practice", "Beginner", "Free", "Kaggle", "https://www.kaggle.com/learn/python", "Python,Pandas", "Short interactive lessons with exercises in the browser."),
    ("freeCodeCamp: Scientific Computing with Python", "Course", "Beginner", "Free", "freeCodeCamp", "https://www.freecodecamp.org/learn/scientific-computing-with-python/", "Python,Data Structures", "Certification-style curriculum with projects."),
    ("Corey Schafer (Python tutorials)", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@coreyms", "Python,Django,Flask", "Clear, patient Python and Django walkthroughs."),
    ("Tech With Tim", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@TechWithTim", "Python,Machine Learning", "Python projects, game dev and ML tutorials."),
    ("PCEP / PCAP Python Certifications", "Certification", "Intermediate", "Paid", "Python Institute", "https://pythoninstitute.org/", "Python", "Vendor-neutral Python programming certifications."),
    ("Python Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/python", "Python", "Step-by-step visual roadmap for Python developers."),
    ("Django Official Tutorial", "Documentation", "Intermediate", "Free", "djangoproject.com", "https://docs.djangoproject.com/en/stable/intro/tutorial01/", "Django,Python,SQL", "Build a polls app with the Django framework."),
    ("Flask Official Tutorial", "Documentation", "Intermediate", "Free", "palletsprojects.com", "https://flask.palletsprojects.com/en/stable/tutorial/", "Flask,Python,REST API", "Create a blog app with Flask."),
    ("FastAPI Official Tutorial", "Documentation", "Intermediate", "Free", "fastapi.tiangolo.com", "https://fastapi.tiangolo.com/tutorial/", "FastAPI,Python,REST API", "Path operations, Pydantic, dependency injection, async."),
    ("Pytest Documentation", "Documentation", "Intermediate", "Free", "docs.pytest.org", "https://docs.pytest.org/en/stable/getting-started.html", "Pytest,Testing,Python", "Write and run tests the Pythonic way."),
])

_add("Java", [
    ("Dev.java Learn", "Documentation", "Beginner", "Free", "Oracle (dev.java)", "https://dev.java/learn/", "Java,OOP", "Official modern Java learning hub."),
    ("Java Programming MOOC", "Course", "Beginner", "Free", "University of Helsinki", "https://java-programming.mooc.fi/", "Java,OOP,Data Structures", "Hands-on Java course with automatic exercise checking."),
    ("Spring Guides", "Documentation", "Intermediate", "Free", "spring.io", "https://spring.io/guides", "Spring Boot,Java,REST API", "Short official guides for REST, data, security and more."),
    ("Telusko (Java & Spring)", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@Telusko", "Java,Spring Boot,Python", "Popular Indian channel for Java, Spring and Python."),
    ("Baeldung Spring & Java", "Documentation", "Intermediate", "Free", "baeldung.com", "https://www.baeldung.com/", "Java,Spring Boot,JUnit", "Detailed Spring and Java tutorials with code."),
    ("Oracle Java SE Certification", "Certification", "Intermediate", "Paid", "Oracle University", "https://education.oracle.com/", "Java", "Oracle Certified Associate/Professional Java SE programmer."),
    ("Java Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/java", "Java,Spring Boot", "Roadmap from core Java to Spring and microservices."),
    ("Spring Boot Roadmap", "Roadmap", "Intermediate", "Free", "roadmap.sh", "https://roadmap.sh/spring-boot", "Spring Boot,Java,Microservices", "What to learn for Spring Boot careers."),
])

_add("C & C++", [
    ("Learn-C.org", "Interactive Practice", "Beginner", "Free", "learn-c.org", "https://www.learn-c.org/", "C,Data Structures", "Interactive C tutorial in the browser."),
    ("Beej's Guide to C Programming", "Book", "Intermediate", "Free", "beej.us", "https://beej.us/guide/bgc/", "C,Operating Systems", "Friendly, accurate guide to C and pointers."),
    ("LearnCpp.com", "Documentation", "Beginner", "Free", "learncpp.com", "https://www.learncpp.com/", "C++,OOP,Data Structures", "The most thorough free modern C++ tutorial."),
    ("cppreference.com", "Documentation", "Intermediate", "Free", "cppreference.com", "https://en.cppreference.com/", "C++", "Authoritative C and C++ standard library reference."),
    ("Microsoft C++ Documentation", "Documentation", "Beginner", "Free", "Microsoft Learn", "https://learn.microsoft.com/en-us/cpp/", "C++", "Tutorials and references for C++ on all platforms."),
    ("The Cherno (C++ series)", "Video Channel", "Intermediate", "Free", "YouTube", "https://www.youtube.com/@TheCherno", "C++,Game Development,Computer Graphics", "In-depth C++ and game-engine programming."),
    ("C++ Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/cpp", "C++", "Roadmap for becoming a C++ developer."),
])

_add("JavaScript & Web", [
    ("MDN Learn Web Development", "Documentation", "Beginner", "Free", "Mozilla", "https://developer.mozilla.org/en-US/docs/Learn_web_development", "HTML,CSS,JavaScript", "The gold-standard free web development curriculum."),
    ("The Modern JavaScript Tutorial", "Documentation", "Beginner", "Free", "javascript.info", "https://javascript.info/", "JavaScript", "From basics to advanced JS with exercises."),
    ("Eloquent JavaScript", "Book", "Intermediate", "Free", "eloquentjavascript.net", "https://eloquentjavascript.net/", "JavaScript,Algorithms", "A classic, free online JavaScript book."),
    ("freeCodeCamp Curriculum", "Course", "Beginner", "Free", "freeCodeCamp", "https://www.freecodecamp.org/learn/", "HTML,CSS,JavaScript,React,Python", "Free certifications with hands-on projects."),
    ("The Odin Project", "Course", "Beginner", "Free", "theodinproject.com", "https://www.theodinproject.com/", "JavaScript,Node.js,Git,React", "Project-based full-stack curriculum."),
    ("Full Stack Open", "Course", "Intermediate", "Free", "University of Helsinki", "https://fullstackopen.com/en/", "React,Node.js,TypeScript,GraphQL,MongoDB", "Modern web development with React, Node and TypeScript."),
    ("React Official Docs (react.dev)", "Documentation", "Beginner", "Free", "react.dev", "https://react.dev/learn", "React,JavaScript", "Interactive official React tutorial."),
    ("Next.js Learn", "Course", "Intermediate", "Free", "Vercel", "https://nextjs.org/learn", "Next.js,React", "Official step-by-step Next.js course."),
    ("TypeScript Handbook", "Documentation", "Intermediate", "Free", "typescriptlang.org", "https://www.typescriptlang.org/docs/handbook/intro.html", "TypeScript", "Official TypeScript guide."),
    ("Vue.js Tutorial", "Documentation", "Beginner", "Free", "vuejs.org", "https://vuejs.org/tutorial/", "Vue.js,JavaScript", "Interactive official Vue tutorial."),
    ("Angular Tutorials", "Documentation", "Intermediate", "Free", "angular.dev", "https://angular.dev/tutorials", "Angular,TypeScript", "Official Angular learning path."),
    ("Tailwind CSS Docs", "Documentation", "Beginner", "Free", "tailwindcss.com", "https://tailwindcss.com/docs", "Tailwind CSS,CSS", "Utility-first CSS framework docs."),
    ("web.dev Learn", "Course", "Beginner", "Free", "Google Chrome team", "https://web.dev/learn", "CSS,HTML,Accessibility,Responsive Design", "Short courses on CSS, accessibility and performance."),
    ("Frontend Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/frontend", "HTML,CSS,JavaScript,React", "Complete frontend developer roadmap."),
    ("Full Stack Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/full-stack", "JavaScript,Node.js,SQL,Git", "Roadmap for full-stack web developers."),
    ("Traversy Media", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@TraversyMedia", "JavaScript,React,Node.js", "Crash courses on web technologies."),
    ("Web Dev Simplified", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@WebDevSimplified", "JavaScript,React,CSS", "Short, clear frontend tutorials."),
    ("Fireship", "Video Channel", "Intermediate", "Free", "YouTube", "https://www.youtube.com/@Fireship", "JavaScript,TypeScript,Cloud Computing", "Fast, dense tech explainers and trends."),
    ("CodeWithHarry", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@CodeWithHarry", "Python,JavaScript,C++,HTML", "Hindi-friendly programming tutorials for beginners."),
    ("Node.js Learn", "Documentation", "Beginner", "Free", "nodejs.org", "https://nodejs.org/en/learn", "Node.js,JavaScript", "Official Node.js learning guides."),
    ("GraphQL Learn", "Documentation", "Intermediate", "Free", "graphql.org", "https://graphql.org/learn/", "GraphQL,REST API", "Official GraphQL introduction."),
    ("Postman Learning Center", "Documentation", "Beginner", "Free", "Postman", "https://learning.postman.com/", "Postman,REST API,API Design", "Learn API testing and design with Postman."),
])

_add("Databases & SQL", [
    ("SQLBolt", "Interactive Practice", "Beginner", "Free", "sqlbolt.com", "https://sqlbolt.com/", "SQL,Database Design", "Bite-size interactive SQL lessons."),
    ("Mode SQL Tutorial", "Documentation", "Beginner", "Free", "mode.com", "https://mode.com/sql-tutorial/", "SQL,Data Analysis", "SQL for analytics from basic to advanced."),
    ("SQLZoo", "Interactive Practice", "Beginner", "Free", "sqlzoo.net", "https://sqlzoo.net/", "SQL", "Practice SQL queries in the browser."),
    ("PostgreSQL Tutorial", "Documentation", "Intermediate", "Free", "postgresqltutorial.com", "https://www.postgresqltutorial.com/", "PostgreSQL,SQL", "Practical PostgreSQL guide."),
    ("Use The Index, Luke", "Book", "Intermediate", "Free", "use-the-index-luke.com", "https://use-the-index-luke.com/", "SQL,Database Design", "How indexes make SQL fast."),
    ("MongoDB University", "Course", "Beginner", "Free", "MongoDB", "https://learn.mongodb.com/", "MongoDB,NoSQL", "Official MongoDB courses and skill badges."),
    ("Redis University", "Course", "Intermediate", "Free", "Redis", "https://university.redis.io/", "Redis,NoSQL", "Official Redis courses."),
    ("Neo4j GraphAcademy", "Course", "Intermediate", "Free", "Neo4j", "https://graphacademy.neo4j.com/", "Neo4j,Database Design", "Graph database courses with certificates."),
    ("CMU Database Systems (15-445)", "Video Course", "Advanced", "Free", "Carnegie Mellon", "https://15445.courses.cs.cmu.edu/", "DBMS,SQL,Database Design", "How database engines really work."),
    ("PostgreSQL Roadmap", "Roadmap", "Intermediate", "Free", "roadmap.sh", "https://roadmap.sh/postgresql-dba", "PostgreSQL,SQL", "Roadmap for PostgreSQL DBAs."),
    ("Gate Smashers (DBMS, OS, CN)", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@GateSmashers", "DBMS,Operating Systems,Computer Networks", "Hindi lectures on CS subjects for exams and interviews."),
])

_add("Data Structures & Algorithms", [
    ("NeetCode Roadmap", "Roadmap", "Intermediate", "Free", "neetcode.io", "https://neetcode.io/roadmap", "Data Structures,Algorithms,Dynamic Programming", "Curated problem roadmap with video solutions."),
    ("LeetCode Explore", "Interactive Practice", "Intermediate", "Freemium", "LeetCode", "https://leetcode.com/explore/", "Data Structures,Algorithms,Competitive Programming", "Guided card-based learning and thousands of problems."),
    ("VisuAlgo", "Tool", "Beginner", "Free", "visualgo.net", "https://visualgo.net/en", "Data Structures,Algorithms,Graph Algorithms", "Animated visualisations of data structures and algorithms."),
    ("CP-Algorithms", "Documentation", "Advanced", "Free", "cp-algorithms.com", "https://cp-algorithms.com/", "Algorithms,Competitive Programming,Graph Algorithms", "Competitive programming algorithm encyclopedia."),
    ("Stanford Algorithms Specialization", "Course", "Intermediate", "Free (paid certificate)", "Coursera", "https://www.coursera.org/specializations/algorithms", "Algorithms,Data Structures", "Rigorous algorithms course by Tim Roughgarden."),
    ("MIT 6.006 Introduction to Algorithms", "Video Course", "Intermediate", "Free", "MIT OpenCourseWare", "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/", "Algorithms,Data Structures", "Full MIT lectures, notes and problem sets."),
    ("takeUforward (Striver)", "Video Channel", "Intermediate", "Free", "YouTube", "https://www.youtube.com/@takeUforward", "Data Structures,Algorithms,Dynamic Programming", "Popular Indian DSA series with the SDE sheet."),
    ("Abdul Bari (Algorithms)", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@abdulbari", "Algorithms,Data Structures,Dynamic Programming", "Classic algorithm explanations."),
    ("Apna College", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@ApnaCollegeOfficial", "Data Structures,Java,C++,Python", "Beginner-friendly DSA and placement prep in Hindi/English."),
    ("Kunal Kushwaha", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@KunalKushwaha", "Data Structures,Java,Git,Open Source? ", "DSA with Java and open-source guidance."),
    ("HackerRank Practice", "Interactive Practice", "Beginner", "Free", "HackerRank", "https://www.hackerrank.com/domains/algorithms", "Algorithms,Data Structures,SQL", "Skills tracks, badges and company challenges."),
    ("CodeChef", "Interactive Practice", "Intermediate", "Free", "CodeChef", "https://www.codechef.com/", "Competitive Programming,Algorithms", "Indian competitive programming platform with contests."),
    ("Codeforces", "Interactive Practice", "Advanced", "Free", "Codeforces", "https://codeforces.com/", "Competitive Programming,Algorithms", "Global rated contests; interviewers recognise ratings."),
    ("Data Structures & Algorithms Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/datastructures-and-algorithms", "Data Structures,Algorithms", "What to study and in which order."),
])

_add("CS Fundamentals", [
    ("CS50x: Introduction to Computer Science", "Video Course", "Beginner", "Free (paid certificate)", "Harvard CS50", "https://cs50.harvard.edu/x/", "C,Python,SQL,Algorithms,Data Structures", "The best-known free CS intro course."),
    ("Operating Systems: Three Easy Pieces", "Book", "Intermediate", "Free", "Univ. of Wisconsin", "https://pages.cs.wisc.edu/~remzi/OSTEP/", "Operating Systems,Concurrency", "Free OS textbook, very readable."),
    ("Computer Networking: A Top-Down Approach (lectures)", "Video Course", "Intermediate", "Free", "Kurose & Ross", "https://gaia.cs.umass.edu/kurose_ross/lectures.php", "Computer Networks,TCP/IP,HTTP,DNS", "Lecture slides and videos for the classic textbook."),
    ("The Missing Semester of Your CS Education", "Video Course", "Beginner", "Free", "MIT", "https://missing.csail.mit.edu/", "Linux,Git,Shell Scripting,Debugging", "Shell, Git, editors and debugging skills."),
    ("Teach Yourself Computer Science", "Roadmap", "Beginner", "Free", "teachyourselfcs.com", "https://teachyourselfcs.com/", "Computer Architecture,Operating Systems,Algorithms,Distributed Systems", "Self-study path through core CS."),
    ("Nand2Tetris", "Course", "Intermediate", "Free", "nand2tetris.org", "https://www.nand2tetris.org/", "Computer Architecture,Compilers,Operating Systems", "Build a computer from logic gates up."),
    ("Refactoring Guru: Design Patterns", "Documentation", "Intermediate", "Freemium", "refactoring.guru", "https://refactoring.guru/design-patterns", "Design Patterns,OOP,Clean Code", "Visual explanations of GoF patterns."),
    ("System Design Primer", "Book", "Intermediate", "Free", "GitHub (donnemartin)", "https://github.com/donnemartin/system-design-primer", "System Design,Distributed Systems,High Level Design", "Learn how to design large-scale systems."),
    ("ByteByteGo", "Documentation", "Intermediate", "Freemium", "bytebytego.com", "https://bytebytego.com/", "System Design,High Level Design", "Diagrams and guides for system design interviews."),
    ("Git Book (Pro Git)", "Book", "Beginner", "Free", "git-scm.com", "https://git-scm.com/book/en/v2", "Git,GitHub", "The official free Git book."),
    ("Learn Git Branching", "Interactive Practice", "Beginner", "Free", "learngitbranching.js.org", "https://learngitbranching.js.org/", "Git", "Visual, interactive Git exercises."),
    ("Jenny's Lectures CS/IT", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@JennyslecturesCSIT", "Data Structures,DBMS,Compilers,Computer Architecture", "Clear lectures on core CS subjects."),
    ("Neso Academy", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@nesoacademy", "Operating Systems,Compilers,Computer Networks,Discrete Mathematics", "University-style lectures across CS and electronics."),
    ("NPTEL Course Catalogue", "Course", "Intermediate", "Free (paid certificate)", "NPTEL / IITs", "https://nptel.ac.in/course.html", "Data Structures,Operating Systems,DBMS,Computer Networks", "IIT/IISc video courses; exam certificate counts in Indian placements."),
    ("SWAYAM", "Course", "Beginner", "Free (paid certificate)", "Govt. of India", "https://swayam.gov.in/", "Computer Networks,Software Engineering", "National MOOC platform with credit-transfer courses."),
    ("Software Engineering Roadmap: Computer Science", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/computer-science", "Algorithms,Operating Systems,DBMS", "Computer science study map."),
    ("Code Review Roadmap", "Roadmap", "Intermediate", "Free", "roadmap.sh", "https://roadmap.sh/code-review", "Code Review,Clean Code", "How to review and be reviewed."),
])

_add("Machine Learning & Data Science", [
    ("Machine Learning Specialization", "Course", "Beginner", "Free (paid certificate)", "DeepLearning.AI / Stanford (Coursera)", "https://www.coursera.org/specializations/machine-learning-introduction", "Machine Learning,Python,Scikit-learn", "Andrew Ng's updated beginner ML course."),
    ("Google Machine Learning Crash Course", "Course", "Beginner", "Free", "Google", "https://developers.google.com/machine-learning/crash-course", "Machine Learning,TensorFlow", "Fast, practical ML intro with exercises."),
    ("Kaggle Learn", "Interactive Practice", "Beginner", "Free", "Kaggle", "https://www.kaggle.com/learn", "Pandas,Machine Learning,Data Visualization,SQL", "Micro-courses: Pandas, ML, SQL, visualization, deep learning."),
    ("scikit-learn User Guide", "Documentation", "Intermediate", "Free", "scikit-learn.org", "https://scikit-learn.org/stable/user_guide.html", "Scikit-learn,Machine Learning", "Official guide to classical ML in Python."),
    ("Pandas: 10 Minutes to pandas", "Documentation", "Beginner", "Free", "pandas.pydata.org", "https://pandas.pydata.org/docs/user_guide/10min.html", "Pandas,Data Analysis", "Quick start for data wrangling."),
    ("NumPy Absolute Beginners Guide", "Documentation", "Beginner", "Free", "numpy.org", "https://numpy.org/doc/stable/user/absolute_beginners.html", "NumPy,Linear Algebra", "Start here for arrays and vectorisation."),
    ("StatQuest with Josh Starmer", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@statquest", "Statistics,Machine Learning,Probability", "Statistics and ML explained simply."),
    ("Khan Academy: Statistics & Probability", "Course", "Beginner", "Free", "Khan Academy", "https://www.khanacademy.org/math/statistics-probability", "Statistics,Probability", "Foundations of statistics."),
    ("3Blue1Brown", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@3blue1brown", "Linear Algebra,Deep Learning,Probability", "Visual maths: linear algebra, calculus, neural nets."),
    ("Mathematics for Machine Learning (book)", "Book", "Intermediate", "Free", "mml-book.com", "https://mml-book.com/", "Linear Algebra,Probability,Machine Learning", "The maths ML engineers need."),
    ("MIT 18.06 Linear Algebra", "Video Course", "Intermediate", "Free", "MIT OpenCourseWare", "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/", "Linear Algebra", "Gilbert Strang's legendary course."),
    ("IBM Data Science Professional Certificate", "Certification", "Beginner", "Free (paid certificate)", "IBM / Coursera", "https://www.coursera.org/professional-certificates/ibm-data-science", "Python,SQL,Data Analysis,Machine Learning", "Job-ready data science certificate."),
    ("Krish Naik", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@krishnaik06", "Machine Learning,Deep Learning,Data Science? ", "Indian ML/DS channel with end-to-end projects."),
    ("CampusX", "Video Channel", "Intermediate", "Free", "YouTube", "https://www.youtube.com/@campusx-official", "Machine Learning,Deep Learning,Python", "Deep, structured ML and DL playlists."),
    ("ML Zoomcamp", "Course", "Intermediate", "Free", "DataTalks.Club", "https://github.com/DataTalksClub/machine-learning-zoomcamp", "Machine Learning,Python,Model Deployment", "Free hands-on ML engineering course."),
    ("Made With ML", "Course", "Intermediate", "Free", "madewithml.com", "https://madewithml.com/", "MLOps,Machine Learning,Model Deployment", "Production ML engineering lessons."),
    ("AI & Data Science Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/ai-data-scientist", "Python,Machine Learning,Statistics", "Roadmap for AI and data scientists."),
    ("MLOps Roadmap", "Roadmap", "Intermediate", "Free", "roadmap.sh", "https://roadmap.sh/mlops", "MLOps,Docker,Kubernetes", "Roadmap for MLOps engineers."),
    ("MLOps Zoomcamp", "Course", "Intermediate", "Free", "DataTalks.Club", "https://github.com/DataTalksClub/mlops-zoomcamp", "MLOps,MLflow,Model Deployment", "Free course on operationalising ML."),
    ("AWS Certified Machine Learning Engineer - Associate", "Certification", "Intermediate", "Paid", "AWS", "https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/", "MLOps,AWS,Machine Learning", "AWS certification for ML engineering."),
    ("Microsoft Azure Data Scientist Associate (DP-100)", "Certification", "Intermediate", "Paid", "Microsoft", "https://learn.microsoft.com/en-us/credentials/certifications/azure-data-scientist/", "Machine Learning,Azure,Python", "Azure ML certification."),
])

_add("Deep Learning & Computer Vision", [
    ("Deep Learning Specialization", "Course", "Intermediate", "Free (paid certificate)", "DeepLearning.AI (Coursera)", "https://www.coursera.org/specializations/deep-learning", "Deep Learning,TensorFlow,Python", "Andrew Ng's five-course deep learning program."),
    ("fast.ai Practical Deep Learning", "Video Course", "Intermediate", "Free", "fast.ai", "https://course.fast.ai/", "Deep Learning,PyTorch,Python", "Top-down, code-first deep learning."),
    ("Neural Networks: Zero to Hero", "Video Course", "Intermediate", "Free", "Andrej Karpathy", "https://karpathy.ai/zero-to-hero.html", "Deep Learning,PyTorch,Transformers", "Build GPT and backprop from scratch."),
    ("PyTorch Tutorials", "Documentation", "Intermediate", "Free", "pytorch.org", "https://pytorch.org/tutorials/", "PyTorch,Deep Learning", "Official PyTorch learning path."),
    ("TensorFlow Tutorials", "Documentation", "Intermediate", "Free", "tensorflow.org", "https://www.tensorflow.org/tutorials", "TensorFlow,Keras,Deep Learning", "Official TensorFlow and Keras guides."),
    ("Stanford CS231n: CNNs for Visual Recognition", "Video Course", "Advanced", "Free", "Stanford", "https://cs231n.stanford.edu/", "Computer Vision,Deep Learning", "Classic computer-vision deep learning course."),
    ("Stanford CS224n: NLP with Deep Learning", "Video Course", "Advanced", "Free", "Stanford", "https://web.stanford.edu/class/cs224n/", "NLP,Transformers,Deep Learning", "Leading NLP course with lectures online."),
    ("OpenCV University & Docs", "Course", "Beginner", "Freemium", "OpenCV", "https://opencv.org/university/", "OpenCV,Computer Vision,Image Processing", "Courses and tutorials from the OpenCV team."),
    ("Ultralytics YOLO Docs", "Documentation", "Intermediate", "Free", "Ultralytics", "https://docs.ultralytics.com/", "YOLO,Computer Vision,Model Deployment", "Train and deploy object detection models."),
    ("Hugging Face Deep RL Course", "Course", "Advanced", "Free", "Hugging Face", "https://huggingface.co/learn/deep-rl-course", "Reinforcement Learning,PyTorch", "Hands-on reinforcement learning."),
    ("NVIDIA Deep Learning Institute", "Course", "Intermediate", "Freemium", "NVIDIA", "https://www.nvidia.com/en-in/training/", "Deep Learning,Computer Vision,Generative Models", "Workshops and certificates on GPU computing and AI."),
    ("spaCy Course", "Course", "Beginner", "Free", "spaCy", "https://course.spacy.io/", "spaCy,NLP,Python", "Free interactive NLP course."),
])

_add("Generative AI & LLMs", [
    ("Anthropic Academy (Skilljar)", "Course", "Beginner", "Free", "Anthropic", "https://anthropic.skilljar.com/", "Claude API,Prompt Engineering,MCP,AI Agents", "Free Claude courses with completion certificates: Claude 101, API, MCP, agent skills."),
    ("Anthropic Learn Hub", "Course", "Beginner", "Free", "Anthropic", "https://anthropic.com/learn", "Claude API,Prompt Engineering,AI Safety", "Guides and learning paths from Anthropic."),
    ("Claude Documentation", "Documentation", "Intermediate", "Free", "Anthropic", "https://docs.claude.com/", "Claude API,Prompt Engineering,Claude Code", "API, prompt engineering, tool use and Claude Code docs."),
    ("Model Context Protocol (MCP)", "Documentation", "Intermediate", "Free", "modelcontextprotocol.io", "https://modelcontextprotocol.io/", "MCP,Model Context Protocol,AI Agents", "Open standard for connecting AI apps to tools and data."),
    ("DeepLearning.AI Short Courses", "Course", "Beginner", "Free", "DeepLearning.AI", "https://www.deeplearning.ai/short-courses/", "LLM,RAG,AI Agents,LangChain,Prompt Engineering", "One-hour hands-on courses with partners (OpenAI, Anthropic, Google, LangChain)."),
    ("Hugging Face LLM Course", "Course", "Intermediate", "Free", "Hugging Face", "https://huggingface.co/learn", "Hugging Face,Transformers,NLP,Fine-tuning", "Free courses: LLMs, agents, diffusion, audio, RL."),
    ("Prompt Engineering Guide", "Documentation", "Beginner", "Free", "promptingguide.ai", "https://www.promptingguide.ai/", "Prompt Engineering,LLM,RAG", "Techniques, papers and examples for prompting."),
    ("OpenAI Platform Docs", "Documentation", "Intermediate", "Free", "OpenAI", "https://platform.openai.com/docs", "OpenAI API,LLM,AI Agents", "API reference and guides for GPT models and agents."),
    ("OpenAI Cookbook", "Documentation", "Intermediate", "Free", "OpenAI", "https://cookbook.openai.com/", "OpenAI API,RAG,Fine-tuning", "Worked examples for common LLM tasks."),
    ("Gemini API Docs", "Documentation", "Intermediate", "Free", "Google AI for Developers", "https://ai.google.dev/gemini-api/docs", "Gemini API,LLM,AI Agents", "Build with Gemini models; free tier available."),
    ("Google AI Studio", "Tool", "Beginner", "Freemium", "Google", "https://aistudio.google.com/", "Gemini API,Prompt Engineering", "Prototype prompts and apps with Gemini in the browser."),
    ("LangChain Academy", "Course", "Intermediate", "Free", "LangChain", "https://academy.langchain.com/", "LangChain,LangGraph,AI Agents,RAG", "Official courses on LangChain and LangGraph."),
    ("LlamaIndex Docs", "Documentation", "Intermediate", "Free", "LlamaIndex", "https://docs.llamaindex.ai/", "LlamaIndex,RAG,Vector Databases", "Data framework for LLM apps and RAG."),
    ("Ollama", "Tool", "Beginner", "Free", "ollama.com", "https://ollama.com/", "Ollama,LLM", "Run open LLMs locally on your laptop."),
    ("Microsoft Generative AI for Beginners", "Course", "Beginner", "Free", "Microsoft", "https://github.com/microsoft/generative-ai-for-beginners", "LLM,Prompt Engineering,RAG", "21-lesson open course with code samples."),
    ("Microsoft AI Agents for Beginners", "Course", "Beginner", "Free", "Microsoft", "https://github.com/microsoft/ai-agents-for-beginners", "AI Agents,LLM,MCP", "Lessons on building AI agents."),
    ("Hugging Face Agents Course", "Course", "Intermediate", "Free", "Hugging Face", "https://huggingface.co/learn/agents-course", "AI Agents,LLM,LangGraph", "Build and certify AI agents."),
    ("LLM Zoomcamp", "Course", "Intermediate", "Free", "DataTalks.Club", "https://github.com/DataTalksClub/llm-zoomcamp", "LLM,RAG,Vector Databases,Elasticsearch", "Free course on building RAG apps."),
    ("AI Engineer Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/ai-engineer", "LLM,Prompt Engineering,RAG,AI Agents", "Roadmap for becoming an AI engineer."),
    ("Prompt Engineering Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/prompt-engineering", "Prompt Engineering,LLM", "Learn prompting fundamentals."),
    ("Google Cloud Generative AI Learning Path", "Course", "Beginner", "Freemium", "Google Cloud Skills Boost", "https://www.cloudskillsboost.google/", "Gemini API,GCP,LLM", "Hands-on labs and badges for generative AI."),
    ("AWS Certified AI Practitioner", "Certification", "Beginner", "Paid", "AWS", "https://aws.amazon.com/certification/certified-ai-practitioner/", "Machine Learning,LLM,AWS", "Foundational AI/ML and GenAI certification."),
    ("Microsoft Azure AI Fundamentals (AI-900)", "Certification", "Beginner", "Paid", "Microsoft", "https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-fundamentals/", "Machine Learning,Azure,NLP", "Entry-level Azure AI certification."),
    ("Elements of AI", "Course", "Beginner", "Free", "University of Helsinki", "https://www.elementsofai.com/", "Machine Learning,AI Safety", "Non-technical introduction to AI."),
    ("Vector Databases: Pinecone Learning Center", "Documentation", "Intermediate", "Free", "Pinecone", "https://www.pinecone.io/learn/", "Pinecone,Vector Databases,RAG", "Guides on embeddings, vector search and RAG."),
    ("ChromaDB Docs", "Documentation", "Beginner", "Free", "Chroma", "https://docs.trychroma.com/", "ChromaDB,Vector Databases,RAG", "Open-source embedding database."),
])

_add("AI Coding Tools & Agents", [
    ("Getting Started with Google Antigravity (Codelab)", "Course", "Beginner", "Free", "Google Codelabs", "https://codelabs.developers.google.com/getting-started-google-antigravity", "Google Antigravity,AI Agents,Agentic Workflows", "Install and use Google's agentic development platform with AI agents."),
    ("Claude Code Docs", "Documentation", "Beginner", "Free", "Anthropic", "https://docs.claude.com/en/docs/claude-code/overview", "Claude Code,AI Agents,Agentic Workflows", "Official docs for Anthropic's terminal and IDE coding agent."),
    ("Claude Code in Action (Anthropic Academy)", "Course", "Intermediate", "Free", "Anthropic", "https://anthropic.skilljar.com/", "Claude Code,Agentic Workflows,MCP", "Free course on running Claude Code on real projects."),
    ("GitHub Copilot Docs", "Documentation", "Beginner", "Freemium", "GitHub", "https://docs.github.com/en/copilot", "GitHub Copilot,Git,GitHub", "Use Copilot for completion, chat and agent mode. Students can often get it free."),
    ("Cursor Docs", "Documentation", "Beginner", "Freemium", "Cursor", "https://cursor.com/docs", "Cursor,AI Agents", "AI-first code editor documentation."),
    ("Gemini CLI & Code Assist", "Documentation", "Beginner", "Freemium", "Google", "https://developers.google.com/gemini-code-assist/docs/overview", "Gemini API,Agentic Workflows", "Google's AI coding assistant docs."),
    ("OpenAI Codex & Agents Guide", "Documentation", "Intermediate", "Free", "OpenAI", "https://platform.openai.com/docs/guides/agents", "AI Agents,OpenAI API,Agentic Workflows", "Build agents with OpenAI tooling."),
    ("Windsurf Docs", "Documentation", "Beginner", "Freemium", "Windsurf", "https://docs.windsurf.com/", "AI Agents,Agentic Workflows", "AI IDE documentation and tutorials."),
    ("Replit Docs", "Documentation", "Beginner", "Freemium", "Replit", "https://docs.replit.com/", "Python,JavaScript,AI Agents", "Cloud IDE with AI agent for building apps."),
    ("Vibe Coding & AI Pair Programming (DeepLearning.AI)", "Course", "Beginner", "Free", "DeepLearning.AI", "https://www.deeplearning.ai/short-courses/", "Agentic Workflows,Prompt Engineering,Testing", "Short courses on building with AI coding assistants."),
    ("Anthropic Prompt Engineering Tutorial (GitHub)", "Course", "Beginner", "Free", "Anthropic", "https://github.com/anthropics/prompt-eng-interactive-tutorial", "Prompt Engineering,Claude API", "Interactive notebook course on prompting Claude."),
    ("Anthropic Cookbook", "Documentation", "Intermediate", "Free", "Anthropic", "https://github.com/anthropics/anthropic-cookbook", "Claude API,RAG,AI Agents", "Code recipes for Claude API, tool use and RAG."),
])

_add("Cloud & DevOps", [
    ("AWS Skill Builder", "Course", "Beginner", "Freemium", "AWS", "https://skillbuilder.aws/", "AWS,Cloud Computing", "Official free digital courses and labs."),
    ("AWS Certified Cloud Practitioner", "Certification", "Beginner", "Paid", "AWS", "https://aws.amazon.com/certification/certified-cloud-practitioner/", "AWS,Cloud Computing", "Entry-level AWS certification."),
    ("AWS Certified Solutions Architect - Associate", "Certification", "Intermediate", "Paid", "AWS", "https://aws.amazon.com/certification/certified-solutions-architect-associate/", "AWS,System Design,VPC", "Most popular AWS associate certification."),
    ("Microsoft Learn", "Course", "Beginner", "Free", "Microsoft", "https://learn.microsoft.com/en-us/training/", "Azure,.NET,Power BI,Cloud Computing", "Free learning paths for Azure, .NET, data and AI."),
    ("Azure Fundamentals (AZ-900)", "Certification", "Beginner", "Paid", "Microsoft", "https://learn.microsoft.com/en-us/credentials/certifications/azure-fundamentals/", "Azure,Cloud Computing", "Foundational Azure certification."),
    ("Google Cloud Skills Boost", "Course", "Beginner", "Freemium", "Google Cloud", "https://www.cloudskillsboost.google/", "GCP,Cloud Computing", "Labs and skill badges for Google Cloud."),
    ("Google Cloud Digital Leader", "Certification", "Beginner", "Paid", "Google Cloud", "https://cloud.google.com/learn/certification/cloud-digital-leader", "GCP,Cloud Computing", "Foundational Google Cloud certification."),
    ("Google Associate Cloud Engineer", "Certification", "Intermediate", "Paid", "Google Cloud", "https://cloud.google.com/learn/certification/cloud-engineer", "GCP,Cloud Computing,IAM", "Hands-on GCP associate certification."),
    ("Docker Get Started", "Documentation", "Beginner", "Free", "docs.docker.com", "https://docs.docker.com/get-started/", "Docker", "Official Docker introduction."),
    ("Kubernetes Basics", "Documentation", "Intermediate", "Free", "kubernetes.io", "https://kubernetes.io/docs/tutorials/kubernetes-basics/", "Kubernetes", "Interactive Kubernetes tutorial."),
    ("KCNA: Kubernetes and Cloud Native Associate", "Certification", "Beginner", "Paid", "Linux Foundation / CNCF", "https://training.linuxfoundation.org/certification/kubernetes-and-cloud-native-associate-kcna/", "Kubernetes,Cloud Computing", "Entry-level cloud-native certification."),
    ("CKA: Certified Kubernetes Administrator", "Certification", "Advanced", "Paid", "Linux Foundation / CNCF", "https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/", "Kubernetes,Linux", "Hands-on Kubernetes admin exam."),
    ("HashiCorp Terraform Associate", "Certification", "Intermediate", "Paid", "HashiCorp", "https://developer.hashicorp.com/certifications/infrastructure-automation", "Terraform,Infrastructure as Code", "Infrastructure as code certification."),
    ("Terraform Tutorials", "Documentation", "Intermediate", "Free", "HashiCorp", "https://developer.hashicorp.com/terraform/tutorials", "Terraform,Infrastructure as Code", "Official hands-on Terraform tutorials."),
    ("GitHub Actions Docs", "Documentation", "Beginner", "Free", "GitHub", "https://docs.github.com/en/actions", "GitHub Actions,CI/CD", "Automate builds, tests and deployments."),
    ("Linux Journey", "Interactive Practice", "Beginner", "Free", "linuxjourney.com", "https://linuxjourney.com/", "Linux,Shell Scripting", "Gentle introduction to Linux."),
    ("Red Hat Linux (RHCSA) Training", "Certification", "Intermediate", "Paid", "Red Hat", "https://www.redhat.com/en/services/training-and-certification", "Linux,Ansible", "Industry-standard Linux admin certification."),
    ("DevOps Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/devops", "DevOps,Linux,Docker,Kubernetes", "Roadmap for DevOps engineers."),
    ("Docker Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/docker", "Docker", "Roadmap for learning Docker."),
    ("Kubernetes Roadmap", "Roadmap", "Intermediate", "Free", "roadmap.sh", "https://roadmap.sh/kubernetes", "Kubernetes", "Roadmap for learning Kubernetes."),
    ("AWS Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/aws", "AWS,Cloud Computing", "Roadmap for AWS."),
    ("TechWorld with Nana", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@TechWorldwithNana", "Docker,Kubernetes,DevOps,CI/CD", "Clear DevOps and Kubernetes video courses."),
    ("Prometheus Docs", "Documentation", "Intermediate", "Free", "prometheus.io", "https://prometheus.io/docs/introduction/overview/", "Prometheus,Observability", "Monitoring and alerting basics."),
    ("Google SRE Books", "Book", "Intermediate", "Free", "Google", "https://sre.google/books/", "SRE,Observability,Incident Response", "Free books on site reliability engineering."),
    ("IBM SkillsBuild", "Course", "Beginner", "Free", "IBM", "https://skillsbuild.org/", "Cloud Computing,Cybersecurity,Data Analysis,Machine Learning", "Free courses and badges from IBM."),
])

_add("Cybersecurity", [
    ("TryHackMe", "Lab / CTF", "Beginner", "Freemium", "TryHackMe", "https://tryhackme.com/", "Cybersecurity,Ethical Hacking,Linux,Network Security", "Guided browser labs and learning paths: Pre-Security, Jr Pentester, SOC Level 1."),
    ("Hack The Box Academy", "Course", "Intermediate", "Freemium", "Hack The Box", "https://academy.hackthebox.com/", "Penetration Testing,Active Directory,Web Application Security", "Structured modules with hands-on targets."),
    ("PortSwigger Web Security Academy", "Course", "Beginner", "Free", "PortSwigger", "https://portswigger.net/web-security", "Web Application Security,Burp Suite,SQL Injection,XSS", "Free, best-in-class web security labs."),
    ("OWASP Top 10", "Documentation", "Beginner", "Free", "OWASP", "https://owasp.org/www-project-top-ten/", "OWASP Top 10,Web Application Security,Secure Coding", "The standard awareness list of critical web risks."),
    ("OWASP Cheat Sheet Series", "Documentation", "Intermediate", "Free", "OWASP", "https://cheatsheetseries.owasp.org/", "Secure Coding,Application Security,Cryptography", "Practical secure-development guidance."),
    ("OWASP Juice Shop", "Lab / CTF", "Beginner", "Free", "OWASP", "https://owasp.org/www-project-juice-shop/", "Web Application Security,OWASP Top 10,Bug Bounty", "Deliberately insecure web app to practice attacks legally."),
    ("OWASP WebGoat", "Lab / CTF", "Intermediate", "Free", "OWASP", "https://owasp.org/www-project-webgoat/", "Web Application Security,Secure Coding,SQL Injection", "Learn vulnerabilities inside a safe app."),
    ("picoCTF", "Lab / CTF", "Beginner", "Free", "Carnegie Mellon", "https://picoctf.org/", "CTF,Cryptography,Reverse Engineering,Linux", "Beginner-friendly capture-the-flag challenges."),
    ("OverTheWire Wargames", "Lab / CTF", "Beginner", "Free", "OverTheWire", "https://overthewire.org/wargames/", "Linux,Ethical Hacking,CTF", "Start with Bandit to learn Linux and security basics."),
    ("PentesterLab", "Lab / CTF", "Intermediate", "Freemium", "PentesterLab", "https://pentesterlab.com/", "Web Application Security,Penetration Testing", "Exercises that teach web hacking from fundamentals."),
    ("Hacker101", "Video Course", "Beginner", "Free", "HackerOne", "https://www.hacker101.com/", "Bug Bounty,Web Application Security", "Free video classes and CTF for bug bounty beginners."),
    ("Bugcrowd University", "Course", "Beginner", "Free", "Bugcrowd", "https://www.bugcrowd.com/hackers/bugcrowd-university/", "Bug Bounty,Web Application Security", "Free training for bug bounty hunters."),
    ("LetsDefend", "Lab / CTF", "Beginner", "Freemium", "LetsDefend", "https://letsdefend.io/", "SOC Operations,SIEM,Incident Response", "Practice as a SOC analyst with real alerts."),
    ("CyberDefenders", "Lab / CTF", "Intermediate", "Freemium", "CyberDefenders", "https://cyberdefenders.org/", "Digital Forensics,Threat Hunting,Incident Response", "Blue-team labs and challenges."),
    ("Blue Team Labs Online", "Lab / CTF", "Intermediate", "Freemium", "Security Blue Team", "https://blueteamlabs.online/", "Digital Forensics,Incident Response,SIEM", "Defensive security investigations."),
    ("Google Cybersecurity Certificate", "Certification", "Beginner", "Free (paid certificate)", "Google / Coursera", "https://www.coursera.org/professional-certificates/google-cybersecurity", "Cybersecurity,Linux,SIEM,Python", "Job-ready entry certificate for security analysts."),
    ("ISC2 Certified in Cybersecurity (CC)", "Certification", "Beginner", "Free", "ISC2", "https://www.isc2.org/certifications/cc", "Cybersecurity,Risk Management,Network Security", "Entry-level certification with free training and exam offers."),
    ("CompTIA Security+", "Certification", "Intermediate", "Paid", "CompTIA", "https://www.comptia.org/certifications/security", "Cybersecurity,Network Security,Cryptography,Risk Management", "Most requested entry-level security certification."),
    ("CompTIA Network+", "Certification", "Beginner", "Paid", "CompTIA", "https://www.comptia.org/certifications/network", "Computer Networks,TCP/IP", "Networking fundamentals certification."),
    ("CompTIA CySA+", "Certification", "Intermediate", "Paid", "CompTIA", "https://www.comptia.org/certifications/cybersecurity-analyst", "SOC Operations,Threat Intelligence,SIEM", "Blue-team analyst certification."),
    ("EC-Council Certified Ethical Hacker (CEH)", "Certification", "Intermediate", "Paid", "EC-Council", "https://www.eccouncil.org/train-certify/certified-ethical-hacker-ceh/", "Ethical Hacking,Penetration Testing", "Widely recognised in Indian IT-services hiring."),
    ("OffSec PEN-200 (OSCP)", "Certification", "Advanced", "Paid", "OffSec", "https://www.offsec.com/courses/pen-200/", "Penetration Testing,Kali Linux,Active Directory", "Hands-on penetration testing certification."),
    ("Microsoft SC-900 Security Fundamentals", "Certification", "Beginner", "Paid", "Microsoft", "https://learn.microsoft.com/en-us/credentials/certifications/security-compliance-and-identity-fundamentals/", "Cybersecurity,IAM Security,Compliance", "Security, compliance and identity basics."),
    ("Microsoft SC-200 Security Operations Analyst", "Certification", "Intermediate", "Paid", "Microsoft", "https://learn.microsoft.com/en-us/credentials/certifications/security-operations-analyst/", "SOC Operations,SIEM,EDR", "Microsoft Sentinel / Defender analyst certification."),
    ("AWS Certified Security - Specialty", "Certification", "Advanced", "Paid", "AWS", "https://aws.amazon.com/certification/certified-security-specialty/", "Cloud Security,AWS,IAM Security", "Advanced AWS security certification."),
    ("Cisco Networking Academy: Cybersecurity", "Course", "Beginner", "Free", "Cisco NetAcad", "https://www.netacad.com/", "Cybersecurity,Computer Networks,Network Security", "Free self-paced Intro to Cybersecurity and CCNA-prep courses."),
    ("SANS Cyber Security Certifications", "Certification", "Advanced", "Paid", "SANS / GIAC", "https://www.sans.org/cyber-security-certifications/", "Digital Forensics,Incident Response,Penetration Testing", "Highly respected GIAC certifications."),
    ("Professor Messer (Security+/Network+/A+)", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@professormesser", "Cybersecurity,Computer Networks,Cryptography", "Free full video courses for CompTIA exams."),
    ("The Cyber Mentor (TCM Security)", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@TCMSecurityAcademy", "Ethical Hacking,Penetration Testing,Active Directory", "Practical ethical hacking courses."),
    ("NetworkChuck", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@NetworkChuck", "Cybersecurity,Computer Networks,Linux", "Beginner-friendly networking and hacking videos."),
    ("John Hammond", "Video Channel", "Intermediate", "Free", "YouTube", "https://www.youtube.com/@_JohnHammond", "Malware Analysis,CTF,Threat Hunting", "CTF walkthroughs and malware analysis."),
    ("IppSec", "Video Channel", "Advanced", "Free", "YouTube", "https://www.youtube.com/@ippsec", "Penetration Testing,CTF,Linux", "Walkthroughs of Hack The Box machines."),
    ("LiveOverflow", "Video Channel", "Intermediate", "Free", "YouTube", "https://www.youtube.com/@LiveOverflow", "Reverse Engineering,Web Application Security,CTF", "Binary exploitation and web security explained."),
    ("David Bombal", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@davidbombal", "Computer Networks,CCNA,Ethical Hacking,Wireshark", "CCNA, Python for networks and security interviews."),
    ("MITRE ATT&CK", "Documentation", "Intermediate", "Free", "MITRE", "https://attack.mitre.org/", "MITRE ATT&CK,Threat Intelligence,Threat Hunting", "Knowledge base of attacker tactics and techniques."),
    ("NIST Cybersecurity Framework", "Documentation", "Intermediate", "Free", "NIST", "https://www.nist.gov/cyberframework", "NIST,Risk Management,Compliance,GRC", "Widely used risk-management framework."),
    ("CISA Free Cybersecurity Training", "Course", "Beginner", "Free", "CISA (US)", "https://www.cisa.gov/cybersecurity-training-exercises", "Cybersecurity,Incident Response", "Free trainings and exercises from CISA."),
    ("CERT-In (India)", "Documentation", "Intermediate", "Free", "Govt. of India", "https://www.cert-in.org.in/", "Cyber Law,Incident Response,Compliance", "India's national cyber agency: advisories and guidelines."),
    ("Splunk Free Training", "Course", "Beginner", "Free", "Splunk", "https://www.splunk.com/en_us/training/free-courses/overview.html", "Splunk,SIEM,SOC Operations", "Free Splunk fundamentals courses."),
    ("Wireshark User Guide", "Documentation", "Beginner", "Free", "wireshark.org", "https://www.wireshark.org/docs/", "Wireshark,Packet Analysis,TCP/IP", "Official packet-analysis documentation."),
    ("Nmap Network Scanning (book)", "Book", "Intermediate", "Free", "nmap.org", "https://nmap.org/book/", "Nmap,Network Security,Vulnerability Assessment", "Official guide to scanning with Nmap."),
    ("Kali Linux Documentation", "Documentation", "Beginner", "Free", "kali.org", "https://www.kali.org/docs/", "Kali Linux,Penetration Testing", "Install and use the Kali penetration-testing distro."),
    ("Metasploit Unleashed", "Course", "Intermediate", "Free", "OffSec", "https://www.offsec.com/metasploit-unleashed/", "Metasploit,Penetration Testing", "Free Metasploit course."),
    ("Cryptography I", "Video Course", "Intermediate", "Free", "Stanford (Coursera)", "https://www.coursera.org/learn/crypto", "Cryptography,Discrete Mathematics", "Dan Boneh's cryptography course."),
    ("Cryptopals Crypto Challenges", "Lab / CTF", "Intermediate", "Free", "cryptopals.com", "https://cryptopals.com/", "Cryptography,Python", "Learn by breaking real cryptosystems."),
    ("Cyber Security Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/cyber-security", "Cybersecurity,Network Security,Linux", "Complete roadmap for security careers."),
    ("AI Red Teaming Roadmap", "Roadmap", "Intermediate", "Free", "roadmap.sh", "https://roadmap.sh/ai-red-teaming", "AI Security,Prompt Engineering,LLM", "Roadmap for attacking and defending AI systems."),
    ("OWASP GenAI Security Project (LLM Top 10)", "Documentation", "Intermediate", "Free", "OWASP", "https://genai.owasp.org/llm-top-10/", "AI Security,LLM,Prompt Engineering", "Top risks for LLM applications: prompt injection and more."),
    ("MITRE ATLAS", "Documentation", "Advanced", "Free", "MITRE", "https://atlas.mitre.org/", "AI Security,Threat Intelligence", "Adversary tactics against AI systems."),
    ("Gandalf Prompt Injection Game", "Lab / CTF", "Beginner", "Free", "Lakera", "https://gandalf.lakera.ai/", "AI Security,Prompt Engineering,LLM", "Trick an LLM into revealing a secret to learn prompt injection."),
    ("flAWS Cloud Security Challenges", "Lab / CTF", "Intermediate", "Free", "flaws.cloud", "http://flaws.cloud/", "Cloud Security,AWS,IAM Security", "Learn common AWS security mistakes."),
    ("Malware Traffic Analysis", "Lab / CTF", "Advanced", "Free", "malware-traffic-analysis.net", "https://www.malware-traffic-analysis.net/", "Malware Analysis,Wireshark,Digital Forensics", "Packet captures and exercises for analysts."),
    ("Ghidra", "Tool", "Advanced", "Free", "NSA", "https://ghidra-sre.org/", "Reverse Engineering,Malware Analysis,Assembly", "Open-source reverse-engineering suite."),
    ("Autopsy Digital Forensics", "Tool", "Intermediate", "Free", "Basis Technology", "https://www.autopsy.com/", "Digital Forensics", "Open-source forensic platform."),
    ("Cloud Security Alliance CCSK", "Certification", "Intermediate", "Paid", "CSA", "https://cloudsecurityalliance.org/education/ccsk", "Cloud Security,Compliance", "Vendor-neutral cloud security knowledge certificate."),
    ("ISO/IEC 27001 Overview", "Documentation", "Intermediate", "Free", "ISO", "https://www.iso.org/standard/27001", "ISO 27001,Compliance,GRC", "International standard for information-security management."),
    ("NPTEL Cyber Security Courses", "Course", "Intermediate", "Free (paid certificate)", "NPTEL / IITs", "https://nptel.ac.in/course.html", "Cybersecurity,Cryptography,Network Security", "Search NPTEL for information security and cryptography courses."),
    ("NASSCOM FutureSkills Prime", "Course", "Beginner", "Freemium", "NASSCOM / MeitY", "https://www.futureskillsprime.com/", "Cybersecurity,Machine Learning,Cloud Computing,Blockchain", "India's reskilling platform for emerging technologies."),
])

_add("Networking", [
    ("Cisco CCNA", "Certification", "Intermediate", "Paid", "Cisco", "https://www.cisco.com/site/us/en/learn/training-certifications/certifications/enterprise/ccna/index.html", "CCNA,Routing & Switching,Computer Networks", "Industry-standard networking certification."),
    ("Cisco Packet Tracer", "Tool", "Beginner", "Free", "Cisco NetAcad", "https://www.netacad.com/", "Computer Networks,Routing & Switching,Network Administration", "Network simulation tool; free via NetAcad."),
    ("Computer Networks (NPTEL)", "Course", "Intermediate", "Free (paid certificate)", "NPTEL", "https://nptel.ac.in/course.html", "Computer Networks,TCP/IP", "University-level networking courses."),
    ("Practical Networking", "Video Channel", "Beginner", "Free", "YouTube", "https://www.youtube.com/@PracticalNetworking", "Computer Networks,TCP/IP,DNS", "Clear explanations of networking concepts."),
])

_add("Mobile Development", [
    ("Android Developers: Courses", "Course", "Beginner", "Free", "Google", "https://developer.android.com/courses", "Android,Kotlin,Jetpack Compose", "Official Android basics and Compose courses."),
    ("Kotlin Docs", "Documentation", "Beginner", "Free", "kotlinlang.org", "https://kotlinlang.org/docs/getting-started.html", "Kotlin", "Official Kotlin guide."),
    ("Apple: SwiftUI Tutorials", "Course", "Beginner", "Free", "Apple", "https://developer.apple.com/tutorials/swiftui", "Swift,SwiftUI,iOS", "Official guided SwiftUI tutorials."),
    ("Swift.org Getting Started", "Documentation", "Beginner", "Free", "swift.org", "https://www.swift.org/getting-started/", "Swift", "Official Swift language start page."),
    ("Flutter Learn", "Course", "Beginner", "Free", "flutter.dev", "https://docs.flutter.dev/get-started/learn-flutter", "Flutter,Dart", "Official Flutter learning path."),
    ("React Native Docs", "Documentation", "Intermediate", "Free", "reactnative.dev", "https://reactnative.dev/docs/getting-started", "React Native,JavaScript", "Official getting started guide."),
    ("Android Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/android", "Android,Kotlin", "Roadmap for Android developers."),
    ("Flutter Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/flutter", "Flutter,Dart", "Roadmap for Flutter developers."),
])

_add("Embedded & IoT", [
    ("Arduino Documentation", "Documentation", "Beginner", "Free", "arduino.cc", "https://docs.arduino.cc/", "Arduino,Microcontrollers,Embedded Systems", "Tutorials and references for Arduino boards."),
    ("Raspberry Pi Documentation", "Documentation", "Beginner", "Free", "raspberrypi.com", "https://www.raspberrypi.com/documentation/", "Raspberry Pi,Linux,IoT", "Official Raspberry Pi guides."),
    ("FreeRTOS Documentation", "Documentation", "Intermediate", "Free", "freertos.org", "https://www.freertos.org/Documentation/00-Overview", "FreeRTOS,RTOS,Embedded C", "Real-time operating system for microcontrollers."),
    ("ROS 2 Documentation", "Documentation", "Intermediate", "Free", "docs.ros.org", "https://docs.ros.org/", "ROS,Robotics,C++,Python", "Official Robot Operating System docs and tutorials."),
    ("ESP32 / Espressif Docs", "Documentation", "Intermediate", "Free", "Espressif", "https://docs.espressif.com/", "ESP32,IoT,Embedded C", "ESP32 programming guides."),
])

_add("Testing & QA", [
    ("Selenium Documentation", "Documentation", "Beginner", "Free", "selenium.dev", "https://www.selenium.dev/documentation/", "Selenium,Test Automation", "Official Selenium WebDriver docs."),
    ("Playwright Docs", "Documentation", "Beginner", "Free", "playwright.dev", "https://playwright.dev/docs/intro", "Playwright,Test Automation,JavaScript", "Modern end-to-end testing."),
    ("Cypress Docs", "Documentation", "Beginner", "Free", "cypress.io", "https://docs.cypress.io/", "Cypress,Test Automation,JavaScript", "Front-end testing guides."),
    ("JMeter User Manual", "Documentation", "Intermediate", "Free", "Apache", "https://jmeter.apache.org/usermanual/index.html", "JMeter,Performance Testing", "Load-testing tool manual."),
    ("ISTQB Foundation Level", "Certification", "Beginner", "Paid", "ISTQB", "https://www.istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0", "Quality Assurance,Manual Testing", "Global software tester certification."),
    ("QA Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/qa", "Quality Assurance,Test Automation", "Roadmap for QA engineers."),
])

_add("Data Engineering & Analytics", [
    ("Data Engineering Zoomcamp", "Course", "Intermediate", "Free", "DataTalks.Club", "https://github.com/DataTalksClub/data-engineering-zoomcamp", "Data Engineering,Airflow,Apache Spark,dbt,Kafka", "Free end-to-end data engineering course."),
    ("Apache Spark Docs", "Documentation", "Intermediate", "Free", "Apache", "https://spark.apache.org/docs/latest/", "Apache Spark,Data Engineering", "Official Spark guide."),
    ("Apache Airflow Docs", "Documentation", "Intermediate", "Free", "Apache", "https://airflow.apache.org/docs/", "Airflow,ETL", "Workflow orchestration docs."),
    ("Apache Kafka Documentation", "Documentation", "Intermediate", "Free", "Apache", "https://kafka.apache.org/documentation/", "Kafka,Data Engineering", "Event streaming platform docs."),
    ("dbt Learn", "Course", "Intermediate", "Free", "dbt Labs", "https://learn.getdbt.com/", "dbt,ETL,Data Warehousing", "Official dbt fundamentals."),
    ("Databricks Academy", "Course", "Intermediate", "Freemium", "Databricks", "https://www.databricks.com/learn", "Databricks,Apache Spark", "Free learning for Databricks and Spark."),
    ("Google Data Analytics Certificate", "Certification", "Beginner", "Free (paid certificate)", "Google / Coursera", "https://www.coursera.org/professional-certificates/google-data-analytics", "Data Analysis,SQL,Tableau,Excel", "Job-ready data analyst certificate."),
    ("Microsoft Power BI Data Analyst (PL-300)", "Certification", "Intermediate", "Paid", "Microsoft", "https://learn.microsoft.com/en-us/credentials/certifications/data-analyst-associate/", "Power BI,Data Visualization,Business Intelligence", "Power BI analyst certification."),
    ("Tableau Public Learning", "Course", "Beginner", "Free", "Tableau", "https://public.tableau.com/app/learn", "Tableau,Data Visualization", "Free Tableau training and resources."),
    ("Data Analyst Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/data-analyst", "Data Analysis,SQL,Excel", "Roadmap for data analysts."),
])

_add("Design & Product", [
    ("Google UX Design Certificate", "Certification", "Beginner", "Free (paid certificate)", "Google / Coursera", "https://grow.google/certificates/ux-design/", "UI/UX Design,Figma,User Research", "Entry-level UX certificate."),
    ("Figma Resource Library", "Documentation", "Beginner", "Free", "Figma", "https://www.figma.com/resource-library/", "Figma,UI/UX Design,Design Systems", "Guides, templates and tutorials."),
    ("UX Design Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/ux-design", "UI/UX Design,User Research", "Roadmap for UX designers."),
    ("Product Manager Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/product-manager", "Product Management,Agile", "Roadmap for product managers."),
    ("Google Technical Writing Courses", "Course", "Beginner", "Free", "Google", "https://developers.google.com/tech-writing", "Technical Writing", "Free technical writing courses from Google."),
])

_add("Blockchain & Game Dev", [
    ("Ethereum Developer Docs", "Documentation", "Intermediate", "Free", "ethereum.org", "https://ethereum.org/en/developers/docs/", "Ethereum,Smart Contracts,Solidity,Web3", "Official Ethereum development guides."),
    ("CryptoZombies", "Interactive Practice", "Beginner", "Free", "CryptoZombies", "https://cryptozombies.io/", "Solidity,Smart Contracts", "Learn Solidity by building a game."),
    ("Solidity Docs", "Documentation", "Intermediate", "Free", "soliditylang.org", "https://docs.soliditylang.org/", "Solidity,Smart Contracts", "Language reference."),
    ("Unity Learn", "Course", "Beginner", "Free", "Unity", "https://learn.unity.com/", "Unity,C#,Game Development", "Official Unity pathways."),
    ("Unreal Engine Learning", "Course", "Intermediate", "Free", "Epic Games", "https://dev.epicgames.com/community/unreal-engine/learning", "Unreal Engine,C++,Game Development", "Official Unreal learning library."),
    ("Blockchain Roadmap", "Roadmap", "Beginner", "Free", "roadmap.sh", "https://roadmap.sh/blockchain", "Blockchain,Web3", "Roadmap for blockchain developers."),
    ("IBM Quantum Learning", "Course", "Intermediate", "Free", "IBM", "https://learning.quantum.ibm.com/", "Quantum Computing,Python", "Learn quantum computing with Qiskit."),
])

_add("Placement & Career (India)", [
    ("TCS NQT / NextStep", "Tool", "Beginner", "Free", "TCS", "https://nextstep.tcs.com/", "Aptitude? ,Data Structures", "TCS hiring portal for campus and off-campus drives."),
    ("Infosys Springboard", "Course", "Beginner", "Free", "Infosys", "https://infyspringboard.onwingspan.com/", "Python,Java,Cloud Computing", "Free learning platform with certificates."),
    ("AICTE Internship Portal", "Tool", "Beginner", "Free", "AICTE", "https://internship.aicte-india.org/", "Software Engineering", "Government internship portal for engineering students."),
    ("Skill India Digital Hub", "Course", "Beginner", "Free", "Govt. of India", "https://www.skillindiadigital.gov.in/", "Cloud Computing,Cybersecurity", "National skilling platform."),
    ("InterviewBit", "Interactive Practice", "Intermediate", "Free", "InterviewBit", "https://www.interviewbit.com/", "Data Structures,Algorithms,System Design", "Structured interview preparation."),
    ("GeeksforGeeks", "Documentation", "Beginner", "Freemium", "GeeksforGeeks", "https://www.geeksforgeeks.org/", "Data Structures,Algorithms,DBMS,Operating Systems", "Huge tutorial library and company-wise interview questions."),
    ("Unstop (Jobs, Internships, Competitions)", "Tool", "Beginner", "Free", "Unstop", "https://unstop.com/", "Competitive Programming,Software Engineering", "Campus opportunities and competitions in India."),
    ("Devfolio Hackathons", "Tool", "Beginner", "Free", "Devfolio", "https://devfolio.co/hackathons", "Software Engineering", "Find hackathons and build a portfolio."),
    ("Google Summer of Code", "Tool", "Intermediate", "Free", "Google", "https://summerofcode.withgoogle.com/", "Git,GitHub,Software Engineering", "Paid open-source mentorship program for students."),
    ("Major League Hacking (MLH)", "Tool", "Beginner", "Free", "MLH", "https://mlh.io/", "Git,Software Engineering", "Student hackathon league and fellowship programs."),
])


def _clean_skills(s: str):
    return [x.strip() for x in s.split(",") if x.strip() and not x.strip().endswith("?")]


def _slug(title: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60]
    return f"res-{base}-{hashlib.sha1(title.encode()).hexdigest()[:6]}"


def build():
    out, seen = [], set()
    for subject, rows in _D.items():
        for title, rtype, level, cost, provider, url, skills, desc in rows:
            if url in seen and not (title, url) in seen:
                pass
            sk = _clean_skills(skills)
            out.append(
                {
                    "slug": _slug(title),
                    "title": title,
                    "topic": sk[0] if sk else subject,
                    "subject": subject,
                    "resource_type": rtype,
                    "description": desc,
                    "difficulty": level,
                    "source": provider[:100],
                    "url": url,
                    "skills": sk,
                    "cost": cost,
                }
            )
    return out


EXTRA_RESOURCES = build()
