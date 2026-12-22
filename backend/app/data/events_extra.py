"""Real-world tech events with venues, so students can open Google Maps and navigate from where they are.

Source: public event listings and organiser announcements as of Dec 2026. Dates and venues can change:
every card shows `source_note` and links to the organiser, so students should confirm before travelling.
Coordinates are approximate venue positions (used only for 'distance from you'); Maps links use the venue name.

Row: (slug, title, category, organizer, start, end, venue, city, lat, lng, mode, tags, prize, url, description, note)
"""
_NOTE = "Dates from public event listings (Dec 2026) - confirm on the organiser's site before travelling."
_ROWS = [
    ("tech4bharat-2026", "Tech4Bharat 2026 Hackathon", "Hackathon", "Tech4Bharat", "2026-12-25", "2026-12-27", "Bangalore Palace", "Bengaluru", 12.9988, 77.5921, "Offline",
     "Hackathon;AI;Full Stack;Product", "₹15 lakh prize pool", "", "Multi-day product hackathon at Bangalore Palace; build solutions for India-scale problems.", _NOTE),
    ("vlsid-2027", "International Conference on VLSI Design (VLSID) 2027", "Conference", "VLSI Society of India", "2027-01-01", "2027-01-05", "Sheraton Grand Bengaluru Whitefield Hotel & Convention Center", "Bengaluru", 12.9855, 77.7286, "Offline",
     "VLSI;Embedded;Hardware;Semiconductors", "", "", "Chip design, EDA and embedded systems conference with tutorials for students.", _NOTE),
    ("ai-india-expo-2027", "AI India Expo 2027", "Expo", "AI India Expo", "2027-01-11", "2027-01-13", "KTPO Whitefield (Karnataka Trade Promotion Organisation)", "Bengaluru", 12.9876, 77.7273, "Offline",
     "AI;Machine Learning;Generative AI;Startups", "", "", "Expo and talks on enterprise AI, GenAI and startups.", _NOTE),
    ("ghc-india-2027", "Grace Hopper Celebration India 2027", "Conference", "AnitaB.org India", "2027-01-20", "2027-01-22", "KTPO Whitefield (Karnataka Trade Promotion Organisation)", "Bengaluru", 12.9876, 77.7273, "Offline",
     "Women in Tech;Career;Hiring;AI", "", "https://ghcindia.anitab.org/", "Large women-in-tech conference with recruiters, workshops and career fair.", _NOTE),
    ("fifth-elephant-winter-2027", "The Fifth Elephant Winter Edition 2027", "Conference", "Hasgeek", "2027-01-22", "2027-01-23", "TERI, Domlur", "Bengaluru", None, None, "Offline",
     "Data Science;AI;Data Engineering;MLOps", "", "https://hasgeek.com/fifthelephant", "Conference on data science, ML engineering and AI in production.", _NOTE),
    ("microsoft-frontier-tour-blr-2027", "Microsoft Frontier Tour: Bengaluru", "Conference", "Microsoft", "2027-02-15", "2027-02-15", "Bengaluru (venue on registration page)", "Bengaluru", None, None, "Offline",
     "AI;Cloud;Azure;Agents", "", "https://www.microsoft.com/en-in/", "Microsoft's one-day AI and cloud showcase for developers and students.", _NOTE),
    ("ai-vibecoding-hackathon-2027", "AI Vibecoding Hackathon 2027", "Hackathon", "Community organisers", "2027-02-21", "2027-02-22", "Bengaluru (venue on registration page)", "Bengaluru", None, None, "Offline",
     "AI;Hackathon;AI Agents;Prompt Engineering", "₹8 lakh prize pool", "", "Build products using AI coding tools and agents over a weekend.", _NOTE),
    ("aiboomi-one-2027", "AIBoomi ONE '27", "Conference", "AIBoomi", "2027-02-27", "2027-03-05", "Bengaluru (venues on event site)", "Bengaluru", None, None, "Offline",
     "AI;Startups;Product", "", "", "Week-long AI startup and builder festival.", _NOTE),
    ("pgconf-india-2027", "PGConf India 2027", "Conference", "PostgreSQL community India", "2027-03-02", "2027-03-05", "Bengaluru (venue on event site)", "Bengaluru", None, None, "Offline",
     "PostgreSQL;SQL;Databases;Backend", "", "https://pgconf.in/", "India's PostgreSQL conference: internals, performance and operations.", _NOTE),
    ("mlds-2027", "Machine Learning Developers Summit (MLDS) 2027", "Conference", "Analytics India Magazine", "2027-03-16", "2027-03-17", "NIMHANS Convention Centre, Hosur Road", "Bengaluru", 12.9435, 77.5951, "Offline",
     "Machine Learning;AI;Data Science;Generative AI", "", "", "ML engineering summit with talks, workshops and hiring.", _NOTE),
    ("gitex-ai-india-2027", "GITEX AI India 2027", "Expo", "GITEX", "2027-06-02", "2027-06-04", "Bengaluru (venue on event site)", "Bengaluru", None, None, "Offline",
     "AI;Startups;Cybersecurity;Cloud", "", "", "Large AI and technology expo with startup and student programmes.", _NOTE),
    ("open-nexus-india-2027", "Open Nexus India (KubeCon + CloudNativeCon + Open Source Summit + PyTorch Conference)", "Conference", "Linux Foundation", "2027-09-09", "2027-09-10", "Bengaluru (venue on event site)", "Bengaluru", None, None, "Offline",
     "Kubernetes;Cloud;Open Source;PyTorch;DevOps", "", "https://events.linuxfoundation.org/", "Cloud-native, open-source and PyTorch community conference in India.", _NOTE),
    ("bengaluru-tech-summit-2027", "Bengaluru Tech Summit 2027", "Conference", "Government of Karnataka", "2027-11-17", "2027-11-19", "Bangalore International Exhibition Centre (BIEC), Madavara", "Bengaluru", 13.0609, 77.4768, "Offline",
     "Startups;AI;Deep Tech;Cybersecurity", "", "https://www.bengalurutechsummit.com/", "Asia's large annual tech summit with a big student and startup presence.", _NOTE),
    ("winter-of-code-6-2027", "Winter of Code 6.0", "Open Source", "Student community", "2027-01-10", "2027-01-20", "Online", "Online", None, None, "Online",
     "Open Source;Git;Python;JavaScript", "", "", "Open-source contribution programme for students.", _NOTE),
    ("united-hacks-v8-2027", "United Hacks V8", "Hackathon", "Major League Hacking", "2027-01-08", "2027-01-10", "Online", "Online", None, None, "Online",
     "Hackathon;Full Stack;AI", "", "https://mlh.io/", "Weekend online hackathon from the MLH season.", _NOTE),
    ("codebuild-2-dtu-2027", "CodeBuild 2.0 (DTU)", "Hackathon", "Delhi Technological University", "2027-01-15", "2027-01-16", "Delhi Technological University", "New Delhi", 28.7500, 77.1170, "Offline",
     "Hackathon;Web;AI", "", "", "College hackathon with national participation.", _NOTE),
    ("defy-27-vit-2027", "Defy'27 (VIT Chennai)", "Hackathon", "VIT Chennai", "2027-01-09", "2027-01-10", "VIT Chennai, Kelambakkam", "Chennai", 12.8406, 80.1534, "Offline",
     "Hackathon;AI;IoT;Cybersecurity", "", "", "Tech fest hackathon track at VIT Chennai.", _NOTE),
    ("hackcelerate-27-2027", "Hackcelerate '27", "Hackathon", "Community organisers", "2027-01-29", "2027-01-30", "Chennai (venue on registration page)", "Chennai", None, None, "Offline",
     "Hackathon;Startups;AI", "", "", "Two-day hackathon in Chennai.", _NOTE),
    # Recurring annual events: no fixed date yet, link out to the organiser.
    ("pycon-india-annual", "PyCon India (annual)", "Conference", "PyCon India Society", "", "", "Usually a Bengaluru venue (see pycon.in)", "Bengaluru", None, None, "Offline",
     "Python;Open Source;Data Science;Web", "", "https://in.pycon.org/", "India's biggest Python conference, normally in Sept/Oct. Check the site for the 2027 city and dates.", "Annual event: date not announced yet."),
    ("nullcon-goa-annual", "nullcon Goa (annual security conference)", "Conference", "nullcon", "", "", "Goa (see nullcon.net)", "Goa", None, None, "Offline",
     "Cybersecurity;Ethical Hacking;Penetration Testing;Reverse Engineering", "", "https://nullcon.net/", "Leading Indian hacker/security conference with trainings and CTF; usually Feb-Mar.", "Annual event: confirm 2027 dates on nullcon.net."),
    ("gsoc-annual", "Google Summer of Code (annual)", "Open Source", "Google", "", "", "Online", "Online", None, None, "Online",
     "Open Source;Git;Python;C++", "Paid stipend", "https://summerofcode.withgoogle.com/", "Paid open-source programme for students; applications normally open in spring.", "Annual programme: check timeline on the official site."),
    ("hacktoberfest-annual", "Hacktoberfest (annual, October)", "Open Source", "DigitalOcean", "", "", "Online", "Online", None, None, "Online",
     "Open Source;Git;GitHub", "", "https://hacktoberfest.com/", "Month-long open-source contribution event every October.", "Annual event."),
    ("sih-annual", "Smart India Hackathon (annual)", "Hackathon", "Ministry of Education & AICTE", "", "", "Nodal centres across India", "India", None, None, "Hybrid",
     "Hackathon;AI;Full Stack;Cybersecurity", "Cash prizes", "https://www.sih.gov.in/", "Nationwide student hackathon solving government and industry problem statements.", "Annual event: problem statements usually released in autumn."),
    ("owasp-bangalore-meetups", "OWASP Bangalore & null Bangalore meetups (monthly)", "Meetup", "OWASP / null community", "", "", "Rotating venues in Bengaluru (see chapter pages)", "Bengaluru", None, None, "Offline",
     "Cybersecurity;Web Application Security;Ethical Hacking;OWASP", "Free", "https://owasp.org/chapters/", "Free community security meetups: talks, demos and CTFs. Great for networking into security roles.", "Check the chapter pages for the next meeting."),
]


def _tags(s: str):
    return [t.strip() for t in s.split(";") if t.strip()]


EXTRA_EVENTS = []
for (slug, title, cat, org, start, end, venue, city, lat, lng, mode, tags, prize, url, desc, note) in _ROWS:
    EXTRA_EVENTS.append(
        {
            "slug": f"evt-{slug}",
            "title": title,
            "category": cat,
            "organizer": org,
            "event_date": start,
            "end_date": end,
            "registration_deadline": "See organiser site",
            "location": venue if mode != "Online" else "Online",
            "venue": venue,
            "city": city,
            "latitude": lat,
            "longitude": lng,
            "mode": mode,
            "eligibility": "Open to engineering students (check organiser rules)",
            "registration_url": url,
            "tags": _tags(tags),
            "prize": prize,
            "description": desc,
            "source_note": note,
            "is_demo": False,
        }
    )
