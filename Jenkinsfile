pipeline {
    agent any

    // Check GitHub every minute; a new commit starts a build automatically.
    triggers { pollSCM('* * * * *') }

    stages {
        stage('Set up environment') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --quiet -r requirements.txt
                '''
            }
        }
        stage('Validate YANG model') {
            steps {
                sh '. .venv/bin/activate && pyang --strict yang/l1-audit-baseline.yang'
            }
        }
        stage('Unit tests') {
            steps {
                sh '. .venv/bin/activate && python -m unittest discover -s tests -t . -v'
            }
        }
        stage('Offline audit test') {
            steps {
                sh '''
                    . .venv/bin/activate
                    # A compliant device must pass (exit code 0)
                    python audit.py --offline samples/compliant.xml \
                        --baseline samples/baseline.sample.json --no-alert
                    # A drifted device must be reported (exit code 1)
                    set +e
                    python audit.py --offline samples/drifted.xml \
                        --baseline samples/baseline.sample.json --no-alert
                    code=$?
                    set -e
                    test "$code" -eq 1
                '''
            }
        }
    }

    post {
        success { echo 'BUILD PASSED: the code on main is safe to use.' }
        failure { echo 'BUILD FAILED: check the console output before merging.' }
    }
}
