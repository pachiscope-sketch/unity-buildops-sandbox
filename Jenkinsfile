pipeline {
    agent any

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    parameters {
        choice(name: 'PLATFORM', choices: ['Android', 'iOS', 'Windows'], description: 'Target build platform.')
        choice(name: 'BUILD_PROFILE', choices: ['Development', 'Staging', 'Production'], description: 'Build configuration profile.')
        booleanParam(name: 'BUILD_ADDRESSABLES', defaultValue: true, description: 'Build Addressables before the app build.')
        booleanParam(name: 'NOTIFY_SLACK', defaultValue: false, description: 'Send Slack notification using Jenkins credentials.')
    }

    environment {
        UNITY_VERSION = '2022.3.40f1'
        BUILD_OUTPUT_DIR = 'Builds'
        LOG_DIR = 'build/logs'
        BUILD_RESULT_JSON = 'build/logs/build-result.json'
        // Slack is read only inside the Notify Slack stage via Jenkins credentials.
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Prepare') {
            steps {
                sh '''
                    set -eu
                    mkdir -p "$BUILD_OUTPUT_DIR" "$LOG_DIR"
                    chmod +x ci/scripts/mock_unity_build.sh || true
                    (python3 --version || python --version)
                '''
            }
        }

        stage('Validate Parameters') {
            steps {
                script {
                    def platforms = ['Android', 'iOS', 'Windows']
                    def profiles = ['Development', 'Staging', 'Production']

                    if (!platforms.contains(params.PLATFORM)) {
                        error("Unsupported PLATFORM: ${params.PLATFORM}")
                    }

                    if (!profiles.contains(params.BUILD_PROFILE)) {
                        error("Unsupported BUILD_PROFILE: ${params.BUILD_PROFILE}")
                    }
                }
            }
        }

        stage('Mock Unity Build') {
            steps {
                withEnv([
                    "PLATFORM=${params.PLATFORM}",
                    "BUILD_PROFILE=${params.BUILD_PROFILE}",
                    "BUILD_ADDRESSABLES=${params.BUILD_ADDRESSABLES}"
                ]) {
                    catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                        sh '''
                            set -eu

                            # Real Unity command examples:
                            # Unity -batchmode -nographics -quit -projectPath . -executeMethod BuildScript.BuildAndroid
                            # Unity -batchmode -nographics -quit -projectPath . -executeMethod BuildScript.BuildIOS
                            # Unity -batchmode -nographics -quit -projectPath . -executeMethod BuildScript.BuildWindows
                            #
                            # This public sample uses a mock build so the pipeline can run without Unity.
                            bash ci/scripts/mock_unity_build.sh "$PLATFORM" "$BUILD_PROFILE" "${MOCK_BUILD_RESULT:-success}"
                        '''
                    }
                }
            }
        }

        stage('Parse Build Log') {
            steps {
                sh '''
                    set -eu
                    PYTHON_BIN="$(command -v python3 || command -v python)"
                    "$PYTHON_BIN" ci/scripts/parse_unity_build_log.py "$LOG_DIR/unity-build.log" > "$BUILD_RESULT_JSON"
                    cat "$BUILD_RESULT_JSON"
                '''

                script {
                    def parsedStatus = sh(
                        returnStdout: true,
                        script: '''
                            set -eu
                            PYTHON_BIN="$(command -v python3 || command -v python)"
                            "$PYTHON_BIN" -c "import json, os; print(json.load(open(os.environ['BUILD_RESULT_JSON'], encoding='utf-8'))['status'])"
                        '''
                    ).trim()

                    env.PARSED_BUILD_STATUS = parsedStatus

                    if (parsedStatus != 'succeeded') {
                        currentBuild.result = 'FAILURE'
                    }
                }
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'build/logs/**, Builds/**', allowEmptyArchive: true
            }
        }

        stage('Notify Slack') {
            when {
                expression { return params.NOTIFY_SLACK }
            }
            environment {
                SLACK_WEBHOOK_URL = credentials('slack-webhook-url')
            }
            steps {
                sh '''
                    set -eu
                    PYTHON_BIN="$(command -v python3 || command -v python)"
                    "$PYTHON_BIN" ci/scripts/notify_slack.py \
                        --result-json "$BUILD_RESULT_JSON" \
                        --webhook-url "$SLACK_WEBHOOK_URL" \
                        --send
                '''
            }
        }
    }

    post {
        always {
            echo "BuildOps sample finished with status: ${currentBuild.currentResult}"
        }
    }
}
