properties([
    disableConcurrentBuilds(),
    buildDiscarder(logRotator(numToKeepStr: '20')),
    parameters([
        string(name: 'PR_NUMBER', description: 'Same-repository pull request number'),
        string(name: 'HEAD_SHA', description: 'Exact GitHub pull request head commit'),
        choice(name: 'GATE_FIXTURE', choices: ['none', 'pip-audit', 'gitleaks'], description: 'Optional negative acceptance check'),
    ]),
])

if (!(params.PR_NUMBER ==~ /[1-9][0-9]*/) || !(params.HEAD_SHA ==~ /[0-9a-f]{40}/)) {
    error('A pull request number and a full commit SHA are required.')
}

timeout(time: 15, unit: 'MINUTES') {
    node('pr-ci') {
        deleteDir()
        withEnv([
            'PR_NUMBER=' + params.PR_NUMBER,
            'HEAD_SHA=' + params.HEAD_SHA,
            'GATE_FIXTURE=' + params.GATE_FIXTURE,
        ]) {
            try {
                stage('Checkout') {
                    sh '/opt/pr-ci/checks.sh checkout'
                }
                stage('bandit') {
                    catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE', catchInterruptions: false) {
                        sh '/opt/pr-ci/checks.sh bandit'
                        archiveArtifacts artifacts: 'bandit-report.json', fingerprint: true, followSymlinks: false
                    }
                }
                ['ruff', 'pip-audit', 'gitleaks', 'terraform', 'pytest'].each { check ->
                    stage(check) {
                        catchError(buildResult: 'FAILURE', stageResult: 'FAILURE', catchInterruptions: false) {
                            sh "/opt/pr-ci/checks.sh ${check}"
                        }
                    }
                }
            } finally {
                deleteDir()
            }
        }
    }
}
