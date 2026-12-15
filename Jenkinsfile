pipeline {
    agent {
        label 'fa23-bai-066-linux'
    }

    options {
        timestamps()
        skipDefaultCheckout(true)
    }

    triggers {
        pollSCM('H/5 * * * *')
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job Name: ${env.JOB_NAME}"
                echo "Build Number: ${env.BUILD_NUMBER}"
                echo "Agent Name: ${env.NODE_NAME}"

                sh 'hostname'
                sh 'python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                catchError(
                    buildResult: 'FAILURE',
                    stageResult: 'FAILURE'
                ) {
                    sh '''
                        .venv/bin/python -m pytest -v tests \
                          --junitxml=pytest-results.xml
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    python3 scripts/junit_to_json.py
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts(
                    artifacts: 'pytest-results.xml,report.json',
                    allowEmptyArchive: true
                )
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    python3 scripts/send_report.py
                '''
            }
        }
    }

    post {
        always {
            junit(
                testResults: 'pytest-results.xml',
                allowEmptyResults: true
            )
        }
    }
}