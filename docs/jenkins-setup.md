# Jenkins setup (macOS, Homebrew)

Every command here is safe to run again.

1. Install and start Jenkins:
   ```
   brew install jenkins-lts
   brew services start jenkins-lts      # use "restart" if it is already running
   ```
2. Open http://localhost:8080. Unlock with the password from:
   ```
   cat ~/.jenkins/secrets/initialAdminPassword
   ```
3. Choose **Install suggested plugins**, then create your admin user.
4. Get the Webex bot token (developer.webex.com, My Webex Apps, Create a Bot) and add the bot to the team room. Find the room ID:
   ```
   export WEBEX_TOKEN=<bot token>
   curl -s -H "Authorization: Bearer $WEBEX_TOKEN" https://webexapis.com/v1/rooms
   ```
   Copy the `id` of your team room.
5. In Jenkins: Manage Jenkins, Credentials, System, Global, Add Credentials. Kind **Secret text**, twice:
   - ID `webex-bot-token`: the bot token
   - ID `webex-room-id`: the room ID

   John types these into Jenkins himself. They are never committed to git or shared in chat.
6. New Item, name `social-coding-app`, type **Pipeline**. Under Pipeline choose **Pipeline script from SCM**, SCM **Git**, Repository URL `<GITHUB_REPO_URL>`, Branch `*/main`, Script Path `Jenkinsfile`. Save.
7. Click **Build Now** once. This makes Jenkins read the Jenkinsfile and arm `pollSCM`, which then checks GitHub every minute.
8. Test: merge a PR into `main`. Within about a minute a build runs and Webex shows the commit author.

## Optional: instant builds with a webhook

```
brew install ngrok
ngrok http 8080
```
In GitHub: Settings, Webhooks, Add webhook. Payload URL `https://<ngrok-host>/github-webhook/`, content type `application/json`, "Just the push event". Polling still works if ngrok is off.
