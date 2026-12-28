# Scaling a skill library

The code for the article
[Scaling a Skill Library](https://chuan2019.github.io/posts/scaling-a-skill-library/). It continues the review agent of the
[previous post](https://chuan2019.github.io/posts/build-skills-not-specialized-agents/):
the library now has 30 skills in six groups, and the agent can run in three layouts.

| `--mode` | Layout |
|---|---|
| `flat` | One agent that sees every skill description |
| `grouped` | One agent that sees group descriptions and opens a group to see its skills |
| `hybrid` | An orchestrator that sees group descriptions, and one worker per group with its own context |

All sample data is fictional. Five skills are complete; the other 25 are kept to a few lines.

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
```

Without AWS, playing back scripted model turns:

```bash
python -m agent samples/month-end "Review the March expense claims and vendor invoices." --mode hybrid --replay tests/replays/hybrid.json
```

With Bedrock: copy `env.example` to `.env.local`, fill in the three values, and leave out `--replay`.
`.env.local` is git-ignored.

To measure how often the model picks the right skill, from a flat list and through groups (needs Bedrock):

```bash
python -m agent.evaluate
```
