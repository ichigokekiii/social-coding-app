---
title: "Social Coding Collaboration App"
toc: true
---

<div class="title-page">
<br/><br/>
<h1>Social Coding Collaboration App</h1>
<p><strong>IT26210 System Integration and Architecture</strong></p>
<p>Final Project Documentation</p>
<br/>
<p>Submitted to: Mike Victorio</p>
<p>Section: 4ITE</p>
<p>University of Santo Tomas</p>
<br/>
<p><strong>Submitted by:</strong></p>
<p>ACUESTA, John Constantine C. (Scrum Leader)<br/>
CENIZA, Emanuel R. (Lead Developer / API Integration)<br/>
ARANETA, Luis Gabriel C. (QA Engineer / Recorder)</p>
<br/>
<p>December 17, 2026</p>
<br/>
<p>Repository: <a href="https://github.com/ichigokekiii/social-coding-app">https://github.com/ichigokekiii/social-coding-app</a></p>
<p>Video and presentation (Google Drive): <a href="https://drive.google.com/drive/folders/1F3EgQXsNkPH_W0zPdj-yRqKjtbzEggFk?usp=sharing">https://drive.google.com/drive/folders/1F3EgQXsNkPH_W0zPdj-yRqKjtbzEggFk?usp=sharing</a></p>
</div>

# 1. Objectives

## General Objective

To design and develop a Social Coding Collaboration App that automates the integration testing of a shared Python REST API script through a Jenkins CI/CD pipeline, and announces the build result in a Webex space whenever a team member merges a change into the `main` branch on GitHub.

## Specific Objectives

1. To implement a collaborative Python command line (CLI) tool, hosted on a shared GitHub repository, that queries the MapQuest Directions API and ipapi.co, so that every team member can add a feature through a branch and a pull request following Agile Scrum practices.
2. To configure a Jenkins pipeline that triggers on every new commit on `main` (the job is configured for `*/main`), creates a Python virtual environment, installs the dependencies and runs the unit tests, so that every team contribution is integrated and checked automatically.
3. To integrate the Webex Messages API into the Jenkins post-build step through `notifier.py`, so that a passed or failed build is announced in a shared Webex space and names the contributing team member.
4. To apply Python unit testing with the `unittest` framework, with HTTP calls mocked, to validate each feature before it is merged.
5. To demonstrate effective use of version control through GitHub: a protected `main` branch, pull request review, squash merges and each member's own pull request and squash-merged commit under their own name.

# 2. Scope and Limitations

## Scope

This project covers the development lifecycle of a Social Coding Collaboration App: a Python tool that is maintained collaboratively on GitHub and tested and announced automatically on every merge. The scope covers these areas.

- REST API development. A Python script (`api_client.py`) that uses the `requests` library to call two public REST APIs over HTTPS and return structured JSON: MapQuest Directions v2 for route distance, time and fuel, and ipapi.co for IP geolocation. The Webex Messages API is a third REST integration, used for notifications.
- CLI user interface. The tool is operated from the command line (`api_client.py route`, `api_client.py ip`). There is no graphical interface.
- Devices. None. This is a software-only CI/CD project. No routers, switches or controllers are configured, so no network device is part of the system.
- GitHub version control. A public repository with a protected `main` branch, feature branches, pull requests, peer review and squash merges.
- CI/CD pipeline (Jenkins host). One Jenkins LTS server, installed with Homebrew on the Scrum Leader's MacBook. It detects new commits on `main` and runs the pipeline defined in the `Jenkinsfile`.
- Webex integration. A Webex bot posts a message to a shared Webex space for every build, with the build result, the commit author, the branch, the build number and a link to the build.
- Python unit testing. Tests written with the built-in `unittest` module cover `api_client.py` and `notifier.py`, and each member adds tests for the feature they contribute.
- Agile practices. Three sprints, defined Scrum roles, asynchronous daily check-ins, a weekly Google Meet sync, user stories and a Kanban board on GitHub Projects.

## Limitations

- The application is built for a lab and academic setting and is not hardened for production. It has no enterprise authentication and no managed secrets store. The MapQuest key is read from the `MAPQUEST_KEY` environment variable and the Webex values are held in Jenkins credentials, and none of them is rotated automatically.
- The pipeline runs on a single Jenkins host, the Scrum Leader's MacBook. If that machine is off or asleep, no build runs. It does not reflect a production DevOps infrastructure.
- The host has no public URL, so Jenkins finds new commits by polling GitHub (`pollSCM`) every minute instead of receiving a webhook. A webhook through a tunnel is optional and was not required for the pipeline to work.
- The project depends on public APIs and their rate limits, uptime and free-tier terms. In particular, ipapi.co limits requests from shared IP addresses and answers HTTP 429 when the limit is hit, so the IP lookup can fail even when the code is correct.
- NETCONF/YANG-based network automation is outside the scope of this project, because the project automates a software workflow and does not configure network devices. Section 3.1 explains where it fits in the wider field.
- A graphical user interface, database persistence and OAuth-based authentication were not implemented and remain in the product backlog.
- The Webex integration is one-way. The bot posts build results and does not read or answer messages from team members.

# 3. Related Literature

This section reviews the technologies and practices behind the Social Coding Collaboration App. It has four parts: network programmability and SDN, REST APIs and Python, CI/CD and DevOps, and Agile, Scrum and testing. For each source we state what it says and how it applies to this project.

## 3.1 Network Programmability and Software-Defined Networking (SDN)

Abuelenain et al. (2021) present network programmability as the practice of managing network infrastructure through code and APIs instead of manual CLI sessions. This is the idea behind the course and behind this project. Our tool does not configure a network, but it follows the same pattern: a Python script talks to remote services through documented HTTPS APIs, and the results are checked by automated tests.

The Open Networking Foundation (2016) describes the SDN architecture as a set of layers in which the control plane is separated from the data plane and exposes programmable interfaces to applications. The report shows why APIs, not consoles, are the interface that automation depends on. In our system the Webex Messages API plays the same role for team communication: an external service is driven by a program rather than by a person typing into a chat window.

Stallings (2016) covers SDN, network functions virtualization and cloud networking, and explains how programmable abstractions reduce the operational work of running a network. We use it as background for the course goal of automating repetitive work, which in this project is running tests and announcing results after each merge.

Nadeau and Gray (2013) trace SDN from OpenFlow to commercial products and show how a central controller gives network-wide visibility through APIs. Their account of the northbound REST interface is relevant to our code, because every external call in it is also a REST request that returns JSON.

Model-driven programmability is the other half of this field. NETCONF (RFC 6241; Enns et al., 2011) is a protocol for installing, changing and deleting the configuration of network devices, using remote procedure calls encoded in XML. YANG (RFC 7950; Bjorklund, 2016) is the data modeling language that defines the structure of the configuration and state data that NETCONF carries. Together they replace screen-scraping of CLI output with typed, validated data. This project does not use them, because it has no network device to configure (see Section 2). It uses the same discipline on a smaller scale: `api_client.py` reads only the fields it needs and raises `ApiError` when the response is missing the expected `route` object or reports an error status, a simple application-level check in place of model validation.

Jackson et al. (2020) is the official cert guide for the DevNet Associate exam and a core reference for the DevNet-style topics of this course. It covers Python, REST APIs, Git, CI/CD and the Webex API in one place, which is the set of skills this project exercises. We used it to decide on the tools (Python, Git, Jenkins, Webex) and for its explanation of authentication with bearer tokens, which `notifier.py` uses.

## 3.2 REST APIs and Python Integration

Fielding (2000) defined Representational State Transfer (REST) as an architectural style with constraints such as client-server separation, statelessness, cacheability and a uniform interface. Every API the project calls is a stateless request over HTTPS that returns a JSON representation of a resource. `_get_json` in `api_client.py` is the single place where such a request is made, checked and decoded.

Masse (2011) turns those constraints into practical rules for resource naming, HTTP methods and status codes. We used the status code rules when deciding how to treat responses: `_get_json` treats any status other than 200 as an error, and the notifier treats a status of 400 or above from Webex as a failure to report. The book also helped us read the URL and query-parameter style of the MapQuest and ipapi.co endpoints.

The Requests documentation (Reitz & the Requests maintainers, n.d.) describes `requests.get`, query parameters, timeouts and the `requests.RequestException` hierarchy. All three network calls in the project use it, each with `timeout=10`, and the exception hierarchy lets `api_client.py` turn any network problem into one error type.

The MapQuest Directions API documentation (MapQuest, n.d.) specifies the `/directions/v2/route` endpoint, the `key`, `from`, `to` and `unit` parameters and the `route` object in the response, with `distance`, `formattedTime` and `fuelUsed`. `get_route_info` is built directly from it, and it also reads the `statuscode` field of the `info` object, where a nonzero value means the route request failed even though the HTTP status is 200. Emanuel's directions feature reads the turn-by-turn `maneuvers` of the same response.

The ipapi.co documentation (ipapi.co, n.d.) describes an unauthenticated JSON endpoint that returns the location of an IP address, including `ip`, `city`, `region`, `country_name`, `latitude`, `longitude` and `org`. `get_ip_location` returns exactly those fields. The documentation also states that the free service is rate limited, which is why a shared IP address can receive HTTP 429, a case our code reports as a clean `ApiError`.

The Webex developer documentation for the Messages API (Cisco Systems, n.d.-a) defines `https://webexapis.com/v1/messages`, the `Bearer` token in the `Authorization` header and a JSON body with `roomId` and `markdown`. The bot guide (Cisco Systems, n.d.-b) explains how a bot account gets a token and must be added to a space before it can post. `send_webex_message` in `notifier.py` is a direct implementation of that request, and the bot setup steps in `docs/jenkins-setup.md` follow the bot guide.

## 3.3 CI/CD Pipelines and DevOps

Humble and Farley (2010) define the deployment pipeline as an automated path that moves every change from version control through build and test stages, so that each commit gets fast, repeatable feedback. Our `Jenkinsfile` is a small deployment pipeline: Checkout, Install and Run Unit Tests, followed by a notification. The book's argument that the pipeline should fail fast on a broken change is why the test stage runs on every commit on `main`.

Kim et al. (2016) describe the Three Ways of DevOps: flow of work from development to operations, fast feedback, and continual learning. The Webex message is our feedback mechanism. Within about a minute of a merge, the whole team can see who changed what and whether the build passed, so a broken change is fixed by the person who still remembers it.

The Jenkins documentation on Pipeline (Jenkins, n.d.-a) and on pipeline syntax (Jenkins, n.d.-b) covers declarative pipelines, the `triggers` block with `pollSCM` and `githubPush`, `post` conditions, and `withCredentials` for injecting secrets without writing them in the file. We used all four. The same documentation describes `catchError`, which we use so that a failing notification step cannot change the result of the build.

The GitHub documentation on pull requests (GitHub, n.d.-a) and on merge methods (GitHub, n.d.-b) explains branch protection, required approvals and the three merge methods. We rely on it for two rules: `main` requires a pull request and one approval, and merges use "Squash and merge". The second rule has a practical reason described in Sections 4.3 and 5, because it decides which name appears in the Webex message. The Git documentation (Git, n.d.) is the reference for the branching, committing and `git log` commands the team used, including `git log -1 --format=%an`, which `notifier.py` runs to find the commit author.

## 3.4 Agile, Scrum and Software Testing

The Scrum Guide (Schwaber & Sutherland, 2020) defines the roles, events and artifacts of Scrum: the sprint, sprint planning, the daily scrum, the sprint review, the retrospective, and the product and sprint backlogs. We adopted a lighter version of it. We worked in three sprints, with a Scrum Leader who plans the sprint, keeps the backlog and coordinates reviews, and a Recorder who keeps the meeting notes. Our check-ins are asynchronous because the team's class schedules conflict, and the weekly Google Meet serves as the planning and review point.

The GitHub Projects documentation (GitHub, n.d.-c) describes boards with custom columns and cards linked to issues and pull requests. Our Kanban board uses four columns, Backlog, In Progress, In Review and Done.

Percival and Gregory (2020) argue for separating the logic that talks to the outside world from the logic that makes decisions, so each part can be tested alone. We followed this by keeping `api_client.py` (API calls) and `notifier.py` (Webex calls) apart, and by giving every network function a `session` parameter whose default is the real `requests` module. A test passes in a fake session, and no test needs the network.

The `unittest` documentation (Python Software Foundation, n.d.-a) describes `TestCase`, assertion methods and test discovery, and the `unittest.mock` module documentation (Python Software Foundation, n.d.-b) describes `patch` and `MagicMock`. The pipeline runs `python -m unittest discover` and every test replaces the real HTTP call with a mock, so the tests are fast and give the same result on any machine, including the Jenkins host.

# 4. Implementation

## 4.1 Team Dynamics and Agile Process

The team worked under Scrum in three sprints. Roles were assigned at the start and stayed fixed for the whole project. Table 1 lists the roles and Table 2 the sprints.

| Role | Member | Responsibilities |
|---------------------|------------------------|--------------------------------------------|
| Scrum Leader | ACUESTA, John Constantine C. | Sprint planning, backlog, pull request approvals, Jenkins host, trip-summary feature |
| Lead Developer / API Integration | CENIZA, Emanuel R. | `api_client.py`, Webex notifier, directions feature |
| QA Engineer / Recorder | ARANETA, Luis Gabriel C. | Unit tests, Jenkins pipeline testing, input validation feature, meeting notes |

Table: Team roles and responsibilities.

| Sprint | Focus |
|----------|--------------------------------------------------------------------|
| Sprint 1 | REST client (`api_client.py`) and its unit tests |
| Sprint 2 | Webex notifier (`notifier.py`) and the Jenkins pipeline |
| Sprint 3 | The three member features, the documentation and the demo video |

Table: Sprint focus.

Our class schedules conflict, so the team could not meet daily. Members posted short async check-ins on Messenger and Google Chat (what I did, what I will do, any blockers), and the team met once a week on Google Meet to plan, review and clear blockers. Every CI result arrives in the Webex space, which also serves as a shared status board.

The product backlog is a Kanban board on GitHub Projects with four columns: Backlog, In Progress, In Review and Done. User stories are written in the form "As a ... I want ... so that ...", for example: *As a traveler, I want turn-by-turn directions so that I can follow a route step by step.*

Figure 1 shows the team at a meeting and Figure 2 shows the board.

![The team at a project meeting.](screenshots/meet-team.png){width=70%}

![Kanban board on GitHub Projects with the Backlog, In Progress, In Review and Done columns.](screenshots/kanban.png){width=95%}

## 4.2 System Architecture

The system is event driven. A member pushes a feature branch to GitHub and opens a pull request. After review, the pull request is squash-merged into `main`. Jenkins, running on the Scrum Leader's MacBook, detects the new commit, checks out the code, builds a virtual environment, runs the unit tests and calls `notifier.py` with the result. The notifier posts to a Webex space. Separately, the CLI application calls the MapQuest and ipapi.co REST APIs. Figure 3 shows the system.

The components are as follows.

- Team laptops and GitHub. Members write code on their own machines and push feature branches. GitHub holds the repository, runs the pull request review and enforces the protection rule on `main` (a pull request and one approval).
- Jenkins. Jenkins LTS runs on the Scrum Leader's MacBook, installed with Homebrew (`docs/jenkins-setup.md`). The host has no Docker and no public URL, so the `Jenkinsfile` uses `pollSCM('* * * * *')`, which checks GitHub every minute, and `githubPush()`, which gives instant builds if a webhook is configured.
- `api_client.py`. It holds `get_route_info` and `get_ip_location`, a shared helper `_get_json` and an `ApiError` exception, and a `main` function that implements the CLI commands `route` and `ip`. The helper sets a ten-second timeout, turns network errors, non-200 statuses and invalid JSON into `ApiError`, and reports only the bare URL and the exception type, so a network error never prints the MapQuest key that travels in the query string.
- `notifier.py`. It builds the message with `build_message`, posts it with `send_webex_message` and finds the author with `get_commit_author`. `main` catches every exception and always returns 0, so a Webex problem cannot change the build result.
- Member features. Three modules were developed as separate files and added through each member's own pull request: `directions.py` (Emanuel), `validators.py` (Luis) and `trip_summary.py` (John). Because each feature is a new module, three people could work in parallel without editing the same lines.
- External services. MapQuest Directions v2 (key in the `MAPQUEST_KEY` environment variable), ipapi.co (no key) and the Webex Messages API (bot token). All are called over HTTPS and return JSON.

![System architecture of the Social Coding Collaboration App.](architecture.png){width=60%}

Figure 4 shows the sequence of one change, from push to Webex message.

![Sequence of a change from pull request to Webex notification.](workflow.png){width=75%}

## 4.3 Development and Version Control

All code is hosted in the public repository <https://github.com/ichigokekiii/social-coding-app>. The team used a feature-branch workflow with these branch types:

- `main`: protected. Direct pushes are disabled and a change needs a pull request and one approval.
- `feature/*`: a new feature, for example a new module.
- `test/*`: new or changed tests.
- `fix/*`: a bug fix.
- `docs/*`: documentation, including this paper.

Pull request and review. The author opens a pull request that describes the change. At least one other member reads the diff, comments in the review and approves. Another member always reviews, so the Scrum Leader's own pull request is approved by a teammate, and the change is merged with Squash and merge. Merging is allowed only this way. A plain merge commit is authored by whoever clicks the merge button, while a squashed commit keeps the pull request author. The Webex message names the commit author, so with squash merges it names the member who wrote the change.

Merge conflicts are rare. Each member's feature is a new module with its own test file (`directions.py`, `validators.py`, `trip_summary.py`), so two pull requests seldom touch the same lines.

Commit convention. Messages start with a type: `feat:`, `test:`, `fix:`, `docs:` or `chore:`, followed by a short description, for example "feat: add MapQuest route parsing". The type prefix tells a reader what each commit did.

Figure 5 shows a reviewed pull request and Figure 6 shows the commit history.

![A pull request reviewed and approved by a teammate, then squash-merged by its author.](screenshots/pr-review.png){width=62%}

![Commit history on `main` in the public repository, showing the commit type prefixes and commits from three authors.](screenshots/commit-history.png){width=70%}

## 4.4 Testing and CI/CD Pipeline

### Test plan

The unit tests run without the network. Every HTTP call is replaced by a mock, so the tests give the same result on every machine and never use the MapQuest key or the Webex token. The two files on `main` contain 23 tests in total, and each member's feature arrives with its own test file. Table 3 lists the tests.

| Module | Test file | What it proves |
|----|----|----|
| `api_client.py` | `test_api_client.py` | Route and IP parsing; the key, locations and unit are sent as query parameters; metric units; MapQuest error codes, HTTP errors, network errors and non-JSON bodies raise `ApiError`; the error text does not contain the API key; the CLI returns 0 on success and 1 on error |
| `notifier.py` | `test_notifier.py` | Success and failure messages name the author; the POST goes to Webex with the bearer token and room; a missing token is rejected; `main` returns 0 when the environment is empty, when the network fails and when an unexpected error occurs |
| `directions.py` (Emanuel's pull request) | `test_directions.py` | Narratives are returned in order; the key is read from the environment; missing legs or a bad status code raise `ApiError`; the CLI prints numbered steps |
| `validators.py` (Luis's pull request) | `test_validators.py` | Spaces are stripped; empty or identical places are rejected; IPv4, IPv6 and blank addresses are handled; a bad address is rejected |
| `trip_summary.py` (John's pull request) | `test_trip_summary.py` | The table shows miles and kilometres; missing fuel shows `n/a`; both units are requested; errors return 1; the output is ASCII |

Table: Unit tests by module.

### Mocking

A unit test of `get_route_info` must not call MapQuest: the network may be down, the key may be missing, and the answer changes. The `patch` decorator replaces `requests.get` with a fake object for the duration of one test, and the test chooses what that fake returns. This is the test of the main success path:

```python
class RouteTests(unittest.TestCase):
    @patch('api_client.requests.get')
    def test_returns_distance_on_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            'route': {'distance': 5.4, 'formattedTime': '00:08:32'}}
        result = get_route_info('Manila', 'Quezon City')
        self.assertEqual(result['distance'], 5.4)
        self.assertIn('formattedTime', result)
```

### Jenkins pipeline

The pipeline is declared in the `Jenkinsfile` at the repository root. This is the file as committed:

```groovy
// Announce the build result in Webex. Secrets come from Jenkins credentials.
def notify(String status) {
    withCredentials([
        string(credentialsId: 'webex-bot-token', variable: 'WEBEX_TOKEN'),
        string(credentialsId: 'webex-room-id', variable: 'WEBEX_ROOM')
    ]) {
        // Never let a notify problem change the build result.
        catchError(buildResult: currentBuild.currentResult, stageResult: 'UNSTABLE') {
            sh """
                PY=.venv/bin/python
                [ -x "\$PY" ] || PY=python3
                "\$PY" notifier.py ${status} || echo 'notify skipped'
            """
        }
    }
}

pipeline {
    agent any
    triggers {
        githubPush()
        pollSCM('* * * * *')
    }
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Install') {
            steps { sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements.txt' }
        }
        stage('Run Unit Tests') {
            steps { sh '.venv/bin/python -m unittest discover -s . -p "test_*.py" -v' }
        }
    }
    post {
        success { script { notify('SUCCESS') } }
        failure { script { notify('FAILURE') } }
    }
}
```

The `triggers` block lets Jenkins start a build when it sees a new commit, by polling every minute and, if a webhook reaches it, immediately. The Install stage creates a virtual environment with `python3 -m venv .venv` and installs `requirements.txt`, and the Run Unit Tests stage runs `python -m unittest discover` in it. The `post` section calls `notify`, which loads the credentials `webex-bot-token` and `webex-room-id` with `withCredentials`, so the secrets are never stored in the repository or printed in the log. The call sits inside `catchError`, so a notification problem cannot turn a green build red.

### Webex notification

`notifier.py` is called as `python notifier.py SUCCESS` or `python notifier.py FAILURE`. The two core functions are:

```python
def build_message(author, status, build_number, branch, build_url):
    if status == "SUCCESS":
        head = "✅ Build PASSED"
    else:
        head = "❌ Build FAILED"
    return (f"{head}: commit by **{author}** on `{branch}` "
            f"(build #{build_number}). {build_url}")


def send_webex_message(text, token, room_id, session=requests):
    if not token or not room_id:
        raise ValueError("token and room_id are required")
    resp = session.post(
        WEBEX_URL,
        headers={"Authorization": f"Bearer {token}"},
        json={"roomId": room_id, "markdown": text},
        timeout=10,
    )
    return resp.status_code
```

The message names the commit author (read from `git log -1 --format=%an`), the branch, the build number and the build URL. The Webex payload uses the `markdown` field, so the author name is shown in bold. Figure 7 shows the stage view of a passing build, Figure 8 shows the Webex space and Figure 9 shows a failed build.

![Jenkins stage view of build #1 on `main`. Every stage passed, including the Post Actions stage that sends the Webex message.](screenshots/jenkins-stage-view.png){width=62%}

![The Webex space after four announced builds. Each message names the commit author, and the builds after the squash merges name Emanuel and Luis. The failed build ran on a demo branch.](screenshots/webex-space.png){width=68%}

![A failed Jenkins build. The Run Unit Tests stage fails on a deliberately broken test, so the build is red.](screenshots/jenkins-failed-build.png){width=76%}

# 5. Conclusion with Recommendation

## Conclusion

The Social Coding Collaboration App met its general objective: a collaboratively maintained Python tool is tested by Jenkins on every merge to `main`, and the result is announced in Webex with the name of the member responsible. The five specific objectives were met within three sprints.

1. Collaborative CLI tool. `api_client.py` queries MapQuest and ipapi.co, and three further modules (`directions.py`, `validators.py`, `trip_summary.py`) were added through the members' own pull requests.
2. Jenkins pipeline. The `Jenkinsfile` triggers on new commits with `pollSCM` and `githubPush()` and runs Checkout, Install and Run Unit Tests.
3. Webex integration. `notifier.py` posts the result, the commit author, the branch and the build link to the Webex space, as Figure 8 shows.
4. Unit testing. `test_api_client.py` and `test_notifier.py` hold 23 mocked tests that run in the pipeline, and each member contributes tests for their feature.
5. Version control. `main` is protected, merges are squash-merges after review, and the commit history carries the `feat:`, `test:`, `fix:` and `docs:` conventions.

### Challenges

1. The first repository drifted from the design in this paper. The code and the written design no longer matched, so the team rebuilt the repository to match the design.
2. Webex always named the Scrum Leader. A merge commit's author is whoever clicks merge, so every message named the Scrum Leader. Switching to squash-merge keeps the pull request author as the commit author, and Webex now names the right member.
3. A notifier crash could turn a passing build red. The notifier now always exits 0, and the Jenkins step that calls it is non-fatal.
4. Error text could echo the MapQuest key. The key travels in the URL query string, and a network error message can include the URL. The client now reports only the bare URL and the error type, and a test (`test_network_error_hides_api_key`) covers it.
5. ipapi.co rate-limits shared IP addresses. The service answers HTTP 429. The client reports this as a clean `ApiError`, and the demo leads with MapQuest.
6. The Jenkins host had no Docker and no public URL. The team used Homebrew Jenkins and SCM polling instead of a container and a webhook.
7. Conflicting class schedules. Members could not meet daily, so the team used async check-ins on Messenger and Google Chat and one weekly Google Meet.

## Recommendations

1. Implement a two-way Webex chatbot. The bot only sends messages today. Using Webex webhooks, it could answer questions about build history or list open pull requests.
2. Move CI/CD to a cloud-hosted Jenkins or GitHub Actions. A hosted server removes the dependency on one laptop being on and awake.
3. Add integration tests and coverage reporting. Integration tests against a sandbox would complement the mocked unit tests, and a coverage report could be archived with each build and summarized in the Webex message.
4. Extend the tool with more endpoints and data sources. Additional public APIs would give team members more JSON parsing practice and make the CLI more useful.
5. Containerize the application with Docker. An image would give every member and the Jenkins agent the same Python environment.
6. Rotate roles in future sprints. Rotating the Scrum Leader role would let every member practice planning and coordination alongside coding.
7. Replace polling with a GitHub webhook on a public Jenkins. Builds would start immediately after a merge, and the one-minute polling delay would go away.

### Scaling for an enterprise environment

To scale this for enterprise use, the team would host Jenkins on a managed server with an agent pool (Recommendations 2 and 5), keep the Webex token and MapQuest key in a managed secrets store instead of Jenkins credentials, and trigger builds with a webhook (Recommendation 7).

# 6. References

<div class="refs">

Abuelenain, K., Doyle, J., Karneliuk, A., & Jain, V. (2021). *Network programmability and automation fundamentals*. Cisco Press.

Bjorklund, M. (Ed.). (2016). *YANG 1.1 data modeling language* (RFC 7950). Internet Engineering Task Force. <https://www.rfc-editor.org/info/rfc7950>

Cisco Systems. (n.d.-a). *Messages*. Webex for Developers. Retrieved December 17, 2026, from <https://developer.webex.com/docs/api/v1/messages>

Cisco Systems. (n.d.-b). *Webex bots*. Webex for Developers. Retrieved December 17, 2026, from <https://developer.webex.com/docs/bots>

Enns, R., Bjorklund, M., Schoenwaelder, J., & Bierman, A. (Eds.). (2011). *Network configuration protocol (NETCONF)* (RFC 6241). Internet Engineering Task Force. <https://www.rfc-editor.org/info/rfc6241>

Fielding, R. T. (2000). *Architectural styles and the design of network-based software architectures* [Doctoral dissertation, University of California, Irvine]. <https://ics.uci.edu/~fielding/pubs/dissertation/top.htm>

Git. (n.d.). *Documentation*. Retrieved December 17, 2026, from <https://git-scm.com/doc>

GitHub. (n.d.-a). *About pull requests*. GitHub Docs. Retrieved December 17, 2026, from <https://docs.github.com/en/pull-requests>

GitHub. (n.d.-b). *About merge methods on GitHub*. GitHub Docs. Retrieved December 17, 2026, from <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github>

GitHub. (n.d.-c). *Planning and tracking with Projects*. GitHub Docs. Retrieved December 17, 2026, from <https://docs.github.com/en/issues/planning-and-tracking-with-projects>

Humble, J., & Farley, D. (2010). *Continuous delivery: Reliable software releases through build, test, and deployment automation*. Addison-Wesley.

ipapi.co. (n.d.). *IP address location API*. Retrieved December 17, 2026, from <https://ipapi.co/api/>

Jackson, C., Gooley, J., Iliesiu, A., & Malegaonkar, A. (2020). *Cisco Certified DevNet Associate DEVASC 200-901 official cert guide*. Cisco Press.

Jenkins. (n.d.-a). *Pipeline*. Jenkins User Documentation. Retrieved December 17, 2026, from <https://www.jenkins.io/doc/book/pipeline/>

Jenkins. (n.d.-b). *Pipeline syntax*. Jenkins User Documentation. Retrieved December 17, 2026, from <https://www.jenkins.io/doc/book/pipeline/syntax/>

Kim, G., Humble, J., Debois, P., & Willis, J. (2016). *The DevOps handbook: How to create world-class agility, reliability, and security in technology organizations*. IT Revolution Press.

MapQuest. (n.d.). *Directions API*. MapQuest Developer Network. Retrieved December 17, 2026, from <https://developer.mapquest.com/documentation/directions-api/>

Masse, M. (2011). *REST API design rulebook*. O'Reilly Media.

Nadeau, T. D., & Gray, K. (2013). *SDN: Software defined networks*. O'Reilly Media.

Open Networking Foundation. (2016). *SDN architecture* (TR-521, Issue 1.1). <https://opennetworking.org/wp-content/uploads/2014/10/TR-521_SDN_Architecture_issue_1.1.pdf>

Percival, H., & Gregory, B. (2020). *Architecture patterns with Python: Enabling test-driven development, domain-driven design, and event-driven microservices*. O'Reilly Media.

Python Software Foundation. (n.d.-a). *unittest: Unit testing framework*. Python 3 documentation. Retrieved December 17, 2026, from <https://docs.python.org/3/library/unittest.html>

Python Software Foundation. (n.d.-b). *unittest.mock: Mock object library*. Python 3 documentation. Retrieved December 17, 2026, from <https://docs.python.org/3/library/unittest.mock.html>

Reitz, K., & the Requests maintainers. (n.d.). *Requests documentation*. Retrieved December 17, 2026, from <https://requests.readthedocs.io/>

Schwaber, K., & Sutherland, J. (2020). *The Scrum guide: The definitive guide to Scrum: The rules of the game*. <https://scrumguides.org/scrum-guide.html>

Stallings, W. (2016). *Foundations of modern networking: SDN, NFV, QoE, IoT, and cloud*. Pearson Education.

</div>
