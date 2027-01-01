"""The made-up user, company and mail shown in the README pictures. Nobody here is real."""
LINK = "https://zupayo.example/careers/product-analyst"
FACTS = ["Found that half of new users stopped at the address step. Cutting it to one field took activation from 31% to 44%.",
         "Built the weekly activation dashboard in SQL that the growth team used."]
MAIL = {
    "type": "pitch", "subject": "Product Analyst at Zupayo – Asha Rao", "name": "Asha Rao", "linkedin": "", "first_name": "Priya",
    "job_link": LINK, "job_title": "Product Analyst", "company": "Zupayo", "person_title": "Head of Product", "company_size": 40,
    "posted_job": True,
    "facts": "\n".join(FACTS) + "\nProduct Analyst at Beta Retail. About 1 year of experience.",
    "job_text": "Product Analyst at Zupayo. 2 years of experience. Most users quit at the PAN step. SQL, funnels, user interviews.",
    "body": "Hi Priya,\n\nI saw your post about the Product Analyst role at Zupayo: " + LINK + "\n\n"
            "You wrote that most users quit at the PAN step. At Beta Retail, I found that half of new users stopped at the address step. "
            "Cutting it to one field took activation from 31% to 44%.\n\n"
            "I'd start with the PAN step: finding exactly where users stop and what they are asked just before it.\n\n"
            "To be upfront, I have about 1 year of experience, below the 2 listed; I built the weekly activation dashboard in SQL that "
            "the growth team used.\n\nMy resume is attached. Could we grab 15 minutes to discuss the role?\n\nRegards,\nAsha Rao",
}
SOURCE = """Asha Rao
Product analyst with about 1 year of experience in funnels, dashboards and user interviews.
Education
B.Tech in Computer Science | 2025
Example College | Pune
Experience
Product Analyst | Jan 2026 - Present
Beta Retail | Bengaluru
- Found that half of new users stopped at the address step. Cutting it to one field took activation from 31% to 44%.
- Built the weekly activation dashboard in SQL that the growth team used.
- Ran 14 user interviews with first-time buyers and wrote the notes the design team worked from.
- Set up event tracking for 22 screens in Mixpanel.
Product Intern | Jun 2025 - Dec 2025
Gamma Learning | Pune
- Cleaned 3 years of course data in Python, so the weekly report took 20 minutes instead of 4 hours.
- Compared 2 versions of the sign-up page; the shorter one brought 18% more sign-ups.
Projects
Metro Crowd Map | 2025
- Python app that shows which metro coaches are least full, from 6 weeks of counts taken by hand.
Price Watch | 2024
- Sheet and script that compares grocery prices across 3 shops every morning.
Skills
SQL, Python, Mixpanel, Excel, Power BI, A/B testing, user interviews, funnel analysis"""
e = lambda t, r, s="", sr="", b=(): {k: v for k, v in dict(title=t, right=r, sub=s, sub_right=sr, bullets=list(b)).items() if v}
L = [x[2:] for x in SOURCE.split("\n") if x.startswith("- ")]
RESUME = {
    "source": SOURCE, "profile": "+91 90000 00000, asha@mail.example", "name": "Asha Rao",
    "contact": [{"text": "+91 90000 00000"}, {"text": "asha@mail.example"}],
    "sections": [
        {"heading": "Summary", "entries": [{"text": "Product analyst with about 1 year of experience in **funnels**, **dashboards** and **user interviews**."}]},
        {"heading": "Education", "entries": [e("B.Tech in Computer Science", "2025", "Example College", "Pune")]},
        {"heading": "Experience", "entries": [
            e("Product Analyst", "Jan 2026 - Present", "Beta Retail", "Bengaluru",
              [L[0].replace("from 31% to 44%", "from **31% to 44%**"), L[1].replace("SQL", "**SQL**"), L[2].replace("14 user interviews", "**14 user interviews**"), L[3]]),
            e("Product Intern", "Jun 2025 - Dec 2025", "Gamma Learning", "Pune", [L[5].replace("18% more", "**18% more**"), L[4]])]},
        {"heading": "Projects", "entries": [e("Metro Crowd Map", "2025", b=[L[6]]), e("Price Watch", "2024", b=[L[7]])]},
        {"heading": "Skills", "entries": [{"text": "**SQL**, Python, Mixpanel, Excel, Power BI, A/B testing, **user interviews**, **funnel analysis**"}]},
    ],
}
