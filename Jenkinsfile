pipeline {
  agent any
  options { timestamps(); ansiColor('xterm') }

  stages {
    stage('Checkout') { steps { checkout scm } }

    stage('Build Docker Image') {
      steps { script { dockerImage = docker.build("dpu-tests:${env.BUILD_NUMBER}") } }
    }

    stage('Run Unit Tests in Docker') {
      steps {
        script {
          dockerImage.inside("-u root:root") {
            sh """
              python --version
              python -m pip install --upgrade pip
              pip install -r requirements.txt || true
              python -m unittest -v
            """
          }
        }
      }
    }
  }

  post {
    always {
      // if you later generate JUnit XML, Jenkins will pick it up here
      junit allowEmptyResults: true, testResults: '**/test-results/*.xml'
      archiveArtifacts artifacts: '**/test-results/**/*.xml,coverage.xml', fingerprint: true, allowEmptyArchive: true
    }
  }
}
