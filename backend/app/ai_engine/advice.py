from urllib.parse import quote_plus

from .skills import CATEGORY

PROJECTS = {
    "frontend": "build an accessible job search form with filters and error feedback",
    "backend": "create a validated job listings API with tests",
    "databases": "model a job tracker and write queries for application trends",
    "languages": "write a command-line job tracker with input validation",
    "ai": "compare two text classifiers on a public dataset and explain their errors",
    "data": "visualize trends in a public jobs dataset",
    "cloud": "deploy a small demo with a budget alert",
    "devops": "automate tests and deployment for a small API",
    "testing": "test a sign-in flow including failure cases",
    "security": "review permissions and access controls in your own demo app",
    "tools": "document a reproducible project workflow",
    "soft": "practice explaining a team decision and your specific contribution"
}


def recommend(report, text, info):
    groups = report["groups"]
    result = []
    for tier in ("required", "preferred"):
        for skill in groups["Missing " + tier + " skills"]:
            project = PROJECTS[CATEGORY[skill]]
            result.append({"text": f"{skill} ({tier}) — study the fundamentals, then {project}. "
                           "Describe it only after you can demonstrate your work.",
                           "url": "https://learn.microsoft.com/en-us/training/browse/?terms=" + quote_plus(skill)})
    if "Projects" not in info:
        result.append({"text": "No Projects heading detected. If you have relevant work, describe the problem, your contribution and the outcome."})
    if "Email" not in info:
        result.append({"text": "No email detected. Check that your contact details are readable."})
    terms = [k for k in groups["Keywords"] if k not in text.casefold() and len(k) > 3
             and k not in {"required", "preferred", "skills", "experience", "years", "must", "requirements"}]
    if terms:
        result.append({"text": "Review posting terms such as " + ", ".join(terms[:4]) +
                       ". Use them only where they accurately describe your work."})
    if groups["Matched required skills"]:
        result.append({"text": "Check that a project or work example shows how you used " +
                       ", ".join(groups["Matched required skills"][:3]) + "."})
    if not result:
        result.append({"text": "No specific gaps detected. Review the posting manually for requirements outside the skill dictionary."})
    return result
