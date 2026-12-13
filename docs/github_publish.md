# Publish this project to GitHub

1. Create a new empty repository on GitHub, for example `clay-b2b-prospecting-abm`. Do not initialize it with a README or license because those files are already included here.
2. Open a terminal in this project folder.
3. Initialize Git and make the first commit:

```bash
git init
git add .
git status
git commit -m "Add Clay B2B prospecting and ABM reference pipeline"
```

4. Add the remote URL shown by GitHub and push:

```bash
git branch -M main
git remote add origin https://github.com/<your-username>/clay-b2b-prospecting-abm.git
git push -u origin main
```

5. Open the repository page and check that the Mermaid diagrams render in `README.md` and `docs/architecture.md`.
6. Keep live Clay exports, real contact data, API keys, `.env` files and provider credentials out of the repository. The committed sample data is fictional.

Before publishing, run:

```bash
pytest -q
prospect-pipeline --input data/sample_prospects.csv --output-dir examples/output
```
