# Publish to GitHub (Mac)

1. Unzip the project and open the folder in VS Code.
2. Open the terminal in VS Code and run the project once so the outputs exist:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   make data && make run && make test
   ```
3. Check that `outputs/readout.md` and `outputs/charts/` are present.
4. Create an empty repository on github.com named `mobile-game-ab-test` (no README, no .gitignore).
5. Push:
   ```bash
   git init
   git add .
   git status        # confirm no .csv, .sqlite or outputs/_sample files are listed
   git commit -m "A/B test analysis: Cookie Cats gate placement"
   git branch -M main
   git remote add origin https://github.com/<your-username>/mobile-game-ab-test.git
   git push -u origin main
   ```
6. On the repository page, add a one-line description and topics: `ab-testing`, `sql`, `python`, `statistics`, `data-analysis`.
7. Pin the repository on your GitHub profile.

## Before you share it

- Open the README on GitHub and check the charts render.
- Replace the generic "Skills shown" line if you want your own wording.
- Be ready to explain every number (see `docs/interview_questions.md`).
