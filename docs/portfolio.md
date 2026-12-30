# Portfolio materials

## Resume description

AI Resume Analyzer is a full-stack career planning application that compares
PDF and DOCX resumes with job postings and explains the skill gaps behind
each score.

### Resume bullets

- Built a React and Flask application with cookie-based authentication, a MySQL history dashboard and owner-scoped resume and report deletion.
- Implemented PDF and DOCX parsing, alias-aware skill extraction and an explainable ranking formula using scikit-learn TF-IDF and cosine similarity.
- Automated synthetic document, API and browser tests with pytest, Postman and Playwright, including session renewal, authorization checks and mobile layouts.

## LinkedIn description

I built AI Resume Analyzer to answer a question I had as a student. When a
resume and a job posting use different wording, how can I tell what is
actually missing?

The application compares recognized requirements with evidence in the resume
and shows text similarity separately. For example, it can recognize React.js
as React while explaining why Angular is related. I used React, Flask, MySQL,
PyMuPDF, python-docx and scikit-learn.

I tested both file formats through the browser with synthetic resumes and
verified account separation and deletion. The local application works.
The next evaluation I want to run is a comparison against human-labeled
requirements, especially postings that mix mandatory and preferred skills.

## Technical interview walkthrough

A signed-in user uploads a document. Flask validates the stream, extracts
text, detects sections and stores normalized skills. A second request
combines a saved resume and job description. The backend obtains the resume
through a user-scoped query, calculates the match and commits the job,
report and advice together. React loads the report by id. A separate history
query selects only summary columns for dashboard statistics.

The design separates evidence from interpretation. Exact matches determine
coverage, the two-document TF-IDF model measures vocabulary overlap and rules
generate learning suggestions. Each component can be evaluated independently.
The main tradeoff is that a small curated dictionary is easy to explain but
can miss new tools or ambiguous job language.

## 30 interview questions and answers

1. **What problem does the app solve?** It helps a candidate check how clearly their resume addresses a specific posting and identify concrete learning tasks.
2. **Why use React Router?** Each comparison has a stable address. A shared layout hosts the public pages and a nested workspace groups authenticated views.
3. **Why use a Flask factory?** Each test can construct an application with an isolated database while reusing the same blueprints and extensions.
4. **What is a blueprint?** It groups related routes. Authentication and reporting have separate modules mounted under the same versioned prefix.
5. **Why two parsers?** A PDF stores page content while a DOCX contains structured XML. The extraction libraries expose different representations.
6. **How do you detect a scan?** If a PDF contains images but yields no readable text, the parser explains that OCR is unavailable. Mixed text and image pages remain a limitation.
7. **What upload limits apply?** A bounded read enforces five MiB. The parser also caps PDF pages, DOCX expansion, archive entries and extracted text length.
8. **Why normalize aliases?** JS and JavaScript should contribute one skill even if both appear several times.
9. **Why use custom boundaries?** A word boundary after punctuation may fail for C++ and C#. The matcher checks adjacent characters and tests longer aliases first.
10. **How do related skills affect coverage?** They appear in a separate group. An Angular mention earns no direct React credit.
11. **How are preferred requirements handled?** Heading and phrase rules identify preferences. They inform learning suggestions and can influence text similarity.
12. **What does TF-IDF measure?** Within-document term frequency is weighted by how broadly each term occurs across the fitted documents.
13. **Why use cosine similarity?** It compares the direction of weighted term vectors and reduces the effect of different document lengths.
14. **What is the fitting corpus?** Each comparison fits on the resume and job description. This makes the calculation self-contained but provides weak corpus-wide rarity estimates.
15. **How is coverage calculated?** Divide the size of the required and observed skill intersection by the number of unique required skills.
16. **Why 70/30?** It is an explicit baseline preference for coverage. A labeled validation set would be needed to justify empirically optimized weights.
17. **What if there are no required skills?** Coverage is unavailable. The remaining weights are normalized and the report explains the fallback.
18. **How does semantic matching differ?** An optional sentence encoder compares dense embeddings to capture related wording. The baseline runs without downloaded model weights.
19. **How are recommendations prioritized?** Required gaps precede preferred gaps. Skill categories select project suggestions. Missing sections and terms add conditional advice.
20. **Why use MySQL?** Foreign keys and transactions fit the relationships between accounts, resume versions, job snapshots and report details.
21. **What is normalized?** Resumes have distinct extracted skill rows. Jobs reference resumes and each comparison has separate match and recommendation rows. Variable extracted fields use JSON.
22. **What prevents duplicate reports for a job?** A unique constraint on job_id permits one report per job snapshot. A new comparison creates a new snapshot.
23. **How is partial state avoided?** Job, report, skill comparisons and advice are written in one transaction. A failed transaction rolls back.
24. **How is account isolation enforced?** The API scopes resume and job queries by authenticated user and joins reports to their owning job. Missing and inaccessible ids return 404.
25. **How are passwords protected?** Werkzeug creates salted password hashes and verifies submitted passwords. No API response includes a stored hash.
26. **How does logout invalidate tokens?** Incrementing a user version invalidates earlier access and refresh claims across that account. The response also clears browser cookies.
27. **Why is CSRF protection needed?** Browsers attach cookies automatically. The server also requires a matching value in a custom request header on protected writes.
28. **How do you test the full stack?** Playwright registers a synthetic account, uploads both formats, compares jobs, checks saved records, deletes data, edits the profile and signs out.
29. **What would you optimize first?** Measure parser CPU and memory, move expensive work to isolated workers, and paginate history before scaling the dashboard.
30. **How would you assess quality?** Label skill mentions and requirement priority, calculate precision and recall, and compare rankings with human judgments on held-out examples. Report errors by document format and job family.
