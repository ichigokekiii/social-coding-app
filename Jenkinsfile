// Announce the build result in Webex. Secrets come from Jenkins credentials.
def notify(String status) {
    withCredentials([
        string(credentialsId: 'webex-bot-token', variable: 'WEBEX_TOKEN'),
        string(credentialsId: 'webex-room-id', variable: 'WEBEX_ROOM')
    ]) {
        sh ".venv/bin/python notifier.py ${status}"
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
