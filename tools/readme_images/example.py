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
Product analyst with about 1 year of experience in product analytics, SQL dashboards, funnel analysis and A/B testing for consumer apps. Comfortable talking to users, writing clear notes and working with product, design and engineering teams.
Experience
Product Analyst | Jan 2026 - Present
Beta Retail | Bengaluru
- Found that half of new users stopped at the address step. Cutting it to one field took activation from 31% to 44%.
- Built the weekly activation dashboard in SQL that the growth team used.
- Ran 14 user interviews with first-time buyers and wrote the notes the design team worked from.
- Set up event tracking for 22 screens in Mixpanel and wrote the tracking guide for 3 engineers.
- Ran 6 A/B tests on the cart and checkout pages; 2 were shipped to all users.
- Wrote the monthly retention report, split by city and by first product bought, for the product head.
Product Analyst Intern | Jun 2025 - Dec 2025
Gamma Learning | Pune
- Compared 2 versions of the sign-up page; the shorter one brought 18% more sign-ups.
- Cleaned 3 years of course data in Python, so the weekly report took 20 minutes instead of 4 hours.
- Made a Power BI dashboard of course completion that 5 course managers opened every week.
- Read 400 support tickets, sorted them into 9 problems and shared the top 3 with the product team.
Projects
Metro Crowd Map | 2025
- Python app that shows which metro coaches are least full, from 6 weeks of counts taken by hand.
- Shared it with 60 daily riders; 41 of them still opened it after one month.
Food Delivery Funnel Study | 2025
- Analysed a public set of 50,000 orders in SQL and found that late deliveries cut repeat orders by a third.
- Wrote a 4-page note with the queries, the charts and 3 changes to test first.
Price Watch | 2024
- Sheet and script that compares grocery prices across 3 shops every morning.
Skills
Analytics: SQL, Python, Excel, funnel analysis, retention analysis, A/B testing
Tools: Mixpanel, Power BI, Google Analytics, Google Sheets, Jira, Figma
Product: user interviews, event tracking, dashboards, product requirement notes
Education
B.Tech in Computer Science | 2021 - 2025
Example College of Engineering | Pune
- CGPA 8.4 out of 10. Courses: statistics, databases, machine learning, human-computer interaction.
Achievements
- Won first place among 38 teams in the college product case contest, 2024.
- Led the 12-member college analytics club and ran 5 SQL workshops for juniors.
Certifications
- Example Analytics Certificate, 2025
- Example SQL Advanced Certificate, 2024"""
BOLD = ["from 31% to 44%", "SQL", "14 user interviews", "Mixpanel", "6 A/B tests", "retention report", "18% more sign-ups", "Python", "Power BI",
        "funnel analysis", "A/B testing", "product analytics"]


def bold(line):
    """The words this job asks for, and the results, in bold (first time in the line)."""
    for w in BOLD:
        if w in line and "**" + w not in line:
            line = line.replace(w, f"**{w}**", 1)
    return line


def sections():
    """The source lines as the resume script wants them: nothing added, nothing reworded."""
    heads, out = ("Experience", "Projects", "Skills", "Education", "Achievements", "Certifications"), []
    lines = SOURCE.split("\n")[1:]
    out.append({"heading": "Summary", "entries": [{"text": bold(lines[0])}]})
    for line in lines[1:]:
        if line in heads:
            out.append({"heading": line, "entries": []})
            continue
        entries = out[-1]["entries"]
        if line.startswith("- "):
            if not entries:
                entries.append({"bullets": []})
            entries[-1].setdefault("bullets", []).append(bold(line[2:]))
        elif " | " in line:
            a, b = line.split(" | ")
            if entries and "bullets" not in entries[-1] and out[-1]["heading"] != "Skills":
                entries[-1].update(sub=a, sub_right=b)
            else:
                entries.append({"title": a, "right": b})
        else:
            entries.append({"text": line})
    return out


RESUME = {
    "source": SOURCE, "profile": "Bengaluru, +91 90000 00000, asha@mail.example, linkedin.com/in/asha-rao-example", "name": "Asha Rao",
    "contact": [{"text": t} for t in ("Bengaluru", "+91 90000 00000", "asha@mail.example", "linkedin.com/in/asha-rao-example")],
    "sections": sections(),
}
