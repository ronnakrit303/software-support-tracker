import com.cloudbees.jenkins.plugins.sshcredentials.impl.BasicSSHUserPrivateKey
import com.cloudbees.plugins.credentials.CredentialsScope
import com.cloudbees.plugins.credentials.SystemCredentialsProvider
import com.cloudbees.plugins.credentials.domains.Domain
import hudson.model.ChoiceParameterDefinition
import hudson.model.ParametersDefinitionProperty
import hudson.model.StringParameterDefinition
import hudson.model.Node
import hudson.plugins.sshslaves.SSHLauncher
import hudson.plugins.sshslaves.verifiers.ManuallyTrustedKeyVerificationStrategy
import hudson.security.FullControlOnceLoggedInAuthorizationStrategy
import hudson.security.HudsonPrivateSecurityRealm
import hudson.slaves.DumbSlave
import jenkins.model.Jenkins
import jenkins.model.JenkinsLocationConfiguration
import jenkins.security.ApiTokenProperty
import org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob

def jenkins = Jenkins.get()
def local = new File('/run/pr-ci-local')
def adminFile = new File(local, 'admin-password')
def tokenFile = new File(local, 'api-token')
def sshKeyFile = new File(local, 'agent-key')
def adminId = 'ci-admin'

if (!(jenkins.securityRealm instanceof HudsonPrivateSecurityRealm)) {
    jenkins.securityRealm = new HudsonPrivateSecurityRealm(false)
    jenkins.securityRealm.createAccount(adminId, adminFile.text.trim())
}
def auth = new FullControlOnceLoggedInAuthorizationStrategy()
auth.setAllowAnonymousRead(false)
jenkins.authorizationStrategy = auth
jenkins.numExecutors = 0
jenkins.slaveAgentPort = -1
JenkinsLocationConfiguration.get().setUrl(System.getenv('PR_CI_JENKINS_URL'))

if (!tokenFile.exists()) {
    def user = hudson.model.User.getById(adminId, false)
    def token = user.getProperty(ApiTokenProperty).tokenStore.generateNewToken('Local GitHub PR reporter')
    user.save()
    tokenFile.text = token.plainValue
}

def credentialStore = SystemCredentialsProvider.getInstance().getStore()
def globalDomain = Domain.global()
def sshId = 'pr-ci-agent-ssh'
if (!credentialStore.getCredentials(globalDomain).any { it.id == sshId }) {
    credentialStore.addCredentials(globalDomain, new BasicSSHUserPrivateKey(
        CredentialsScope.SYSTEM, sshId, 'jenkins',
        new BasicSSHUserPrivateKey.DirectEntryPrivateKeySource(sshKeyFile.text), '',
        'SSH for the isolated PR agent'
    ))
}

if (jenkins.getNode('pr-linux') == null) {
    def launcher = new SSHLauncher('agent', 22, sshId)
    launcher.setSshHostKeyVerificationStrategy(new ManuallyTrustedKeyVerificationStrategy(false))
    def node = new DumbSlave('pr-linux', '/home/jenkins/agent', launcher)
    node.numExecutors = 1
    node.mode = Node.Mode.EXCLUSIVE
    node.labelString = 'pr-ci'
    jenkins.addNode(node)
}

def job = jenkins.getItem('pull-request-ci')
if (job == null) {
    job = jenkins.createProject(WorkflowJob, 'pull-request-ci')
}
job.definition = new CpsFlowDefinition(new File('/run/pr-ci-pipeline/Jenkinsfile').text, true)
if (job.getProperty(ParametersDefinitionProperty) == null) {
    job.addProperty(new ParametersDefinitionProperty(
        new StringParameterDefinition('PR_NUMBER', ''),
        new StringParameterDefinition('HEAD_SHA', ''),
        new ChoiceParameterDefinition('GATE_FIXTURE', ['none', 'pip-audit', 'gitleaks'], 'Negative acceptance test'),
    ))
}
job.save()
jenkins.save()
