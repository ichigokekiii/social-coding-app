# Screenshots expected by paper.md

Save each file in this folder with exactly this name, then run `bash docs/paper/build.sh`. A missing file is replaced by a grey labelled placeholder, so the PDF always builds. A placeholder is never overwritten once a real file exists, so delete the placeholder PNG first and drop the real one in its place.

| File | Must show |
|---|---|
| `pr-review.png` | A GitHub pull request with at least one review comment and the approval from a second member, plus the "Squash and merge" button or the merged state |
| `commit-history.png` | The `main` commit list on GitHub (or `git log --oneline`) showing `feat:`, `test:`, `fix:` and `docs:` commits with different member avatars or names |
| `kanban.png` | The GitHub Projects board with the four columns Backlog, In Progress, In Review and Done, with cards in more than one column |
| `jenkins-stage-view.png` | The Jenkins job page, Stage View, showing Checkout, Install and Run Unit Tests as green for the latest builds |
| `webex-space.png` | The Webex space with bot messages for a passing and a failing build, each naming the commit author, build number and branch |
| `jenkins-failed-build.png` | A red Jenkins build (a test failing) with the console output or Stage View, matching the failure message in Webex |
| `meet-team.png` (optional) | The team on the weekly Google Meet call, or a photo of the team, for section 4.1 |
