properties([
    disableConcurrentBuilds(),
    buildDiscarder(logRotator(numToKeepStr: '5', artifactNumToKeepStr: '3')),
    parameters([string(name: 'HEAD_SHA', description: 'Approved commit already on main')]),
])

if (!(params.HEAD_SHA ==~ /[0-9a-f]{40}/)) {
    error('An exact commit on main is required.')
}

timeout(time: 55, unit: 'MINUTES') {
    node('staging-release') {
        deleteDir()
        try {
            dir('source') {
                stage('Checkout trusted application') {
                    withEnv(['RELEASE_SHA=' + params.HEAD_SHA]) {
                        sh '''
                            set -eu
                            git init -q
                            git remote add origin https://github.com/ronnakrit303/software-support-tracker.git
                            git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
                            git merge-base --is-ancestor "$RELEASE_SHA" origin/main
                            git checkout --detach "$RELEASE_SHA"
                            test "$(git rev-parse HEAD)" = "$RELEASE_SHA"
                        '''
                    }
                }
                stage('Test application') {
                    sh '''
                        set -eu
                        python3 -m venv .release-venv
                        .release-venv/bin/pip install --disable-pip-version-check -q -r requirements.txt -r requirements-dev.txt
                        .release-venv/bin/python -m pytest -q
                    '''
                }
                stage('Build and smoke test both images') {
                    withEnv(['RELEASE_SHA=' + params.HEAD_SHA]) {
                        sh '''
                            set -eu
                            mkdir -p ../release
                            candidate=
                            cleanup() {
                                if [ -n "$candidate" ]; then
                                    docker rm -f -v "$candidate" >/dev/null
                                fi
                            }
                            trap cleanup EXIT
                            for flavor in good rollback; do
                                image="sst-staging:$RELEASE_SHA-$flavor"
                                docker build --platform linux/amd64 \
                                    --label "org.opencontainers.image.revision=$RELEASE_SHA" \
                                    --label "org.sst.rehearsal=$flavor" -t "$image" .
                                candidate=$(docker run -d -v /data -p 127.0.0.1::8000 "$image")
                                address=$(docker port "$candidate" 8000/tcp)
                                ok=0
                                for attempt in $(seq 1 30); do
                                    if curl -fsS --max-time 3 "http://$address/health" | grep -q '"database":"readable"'; then
                                        ok=1
                                        break
                                    fi
                                    sleep 2
                                done
                                test "$ok" = 1
                                curl -fsS --max-time 5 \
                                    "http://$address/compare?ubuntu=22.04&python=3.11&postgresql=15" >../release/smoke.html
                                grep -Fq -e '<h2>Ubuntu <span>22.04</span></h2>' -e '<h3>Ubuntu <span>22.04</span></h3>' ../release/smoke.html
                                grep -Fq -e '<h2>Python <span>3.11</span></h2>' -e '<h3>Python <span>3.11</span></h3>' ../release/smoke.html
                                grep -Fq -e '<h2>PostgreSQL <span>15</span></h2>' -e '<h3>PostgreSQL <span>15</span></h3>' ../release/smoke.html
                                test "$(docker inspect --format '{{.Image}}' "$candidate")" = \
                                     "$(docker image inspect --format '{{.Id}}' "$image")"
                                cleanup
                                candidate=
                                bash -o pipefail -c 'docker save "$1" | gzip -n -1 > "$2"' \
                                    sst-save "$image" "../release/$flavor.tar.gz"
                            done
                            python3 - <<'PY'
import hashlib
import json
import os
import subprocess
from pathlib import Path

sha = os.environ["RELEASE_SHA"]
folder = Path("../release")
images = {}
for flavor in ("good", "rollback"):
    tag = f"sst-staging:{sha}-{flavor}"
    image_id = subprocess.check_output(
        ["docker", "image", "inspect", "--format", "{{.Id}}", tag], text=True
    ).strip()
    archive = folder / f"{flavor}.tar.gz"
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    images[flavor] = {"image_id": image_id, "sha256": digest, "archive": archive.name}
if images["good"]["image_id"] == images["rollback"]["image_id"]:
    raise SystemExit("Rollback rehearsal needs a distinct candidate image")
(folder / "manifest.json").write_text(json.dumps({"commit": sha, "images": images}, indent=2))
PY
                        '''
                    }
                }
            }
            stage('Scan release images and generate SBOMs') {
                try {
                    sh 'python3 source/ci/staging/release_security.py release security-evidence'
                } finally {
                    archiveArtifacts artifacts: 'security-evidence/*.json', fingerprint: true, allowEmptyArchive: true
                }
            }
            stage('Archive verified release') {
                archiveArtifacts artifacts: 'release/*.tar.gz,release/manifest.json', fingerprint: true
            }
        } finally {
            deleteDir()
        }
    }
    stage('Staging verification') {
        input id: 'staging-result', message: 'Approve completion after the trusted host verifies Staging',
            ok: 'Verification passed'
    }
}
