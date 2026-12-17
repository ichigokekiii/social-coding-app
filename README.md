# Social Coding Collaboration App

A small Python tool that looks up driving routes (MapQuest) and IP locations (ipapi.co). The real point is the workflow around it: every change goes through a pull request, Jenkins tests every merge to `main`, and a Webex message tells the team who broke or fixed the build.

GitHub: <https://github.com/ichigokekiii/social-coding-app>  |  Video (Google Drive folder): <https://drive.google.com/drive/folders/1F3EgQXsNkPH_W0zPdj-yRqKjtbzEggFk?usp=sharing>

## Team

| Member | Role |
|---|---|
| ACUESTA, John Constantine C. | Scrum Leader |
| CENIZA, Emanuel R. | Lead Developer / API Integration |
| ARANETA, Luis Gabriel C. | QA Engineer / Recorder |

## Architecture

```mermaid
flowchart LR
    Dev[Developer] -->|feature branch, PR, squash-merge| GH[GitHub main]
    GH -->|poll / webhook| J[Jenkins]
    J --> T[unittest]
    T --> N[notifier.py]
    N --> W[Webex room]
    A[api_client.py] --> M[MapQuest]
    A --> I[ipapi.co]
```

## Setup

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export MAPQUEST_KEY=your_key_here
```

## Usage

```
.venv/bin/python api_client.py route "Manila" "Quezon City"
.venv/bin/python api_client.py route "Manila" "Quezon City" --metric
.venv/bin/python api_client.py ip
.venv/bin/python api_client.py ip 8.8.8.8
```

## Run the tests

```
.venv/bin/python -m unittest discover -s . -p "test_*.py" -v
```
Tests never touch the network; HTTP calls are mocked.

## CI/CD and Webex

Jenkins watches `main` (polling every minute, plus a GitHub webhook if reachable). On each merge it creates a venv, runs the unit tests, then runs `notifier.py`. The notifier posts a pass or fail message with the commit author, build number, branch and Jenkins build link to the Webex room. If Webex is down, the build result does not change. The bot token and room ID live only in Jenkins credentials (`webex-bot-token`, `webex-room-id`). Setup steps: [docs/jenkins-setup.md](docs/jenkins-setup.md).

**Before the demo:** each member sets their full name in their GitHub profile and runs `git config --global user.name "Full Name"`, so Webex shows real names. Do one dry-run merge before recording.

## Branching and commits

- Work on a branch, open a pull request, get one review.
- Merge with **Squash and merge**, so the commit author is the PR author and Webex names the right person.
- Commit prefixes: `feat:`, `test:`, `fix:`, `docs:`, `chore:`.
