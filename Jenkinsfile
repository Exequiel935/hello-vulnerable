pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    environment {
        IMAGE_NAME = "hello-vulnerable"
        CONTAINER_NAME = "hello-test"
        NETWORK = "devsecops-net"
    }

    stages {
        stage('Build') {
            steps {
                echo 'Construyendo imagen Docker...'
                sh 'docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest .'
            }
        }

        stage('Test') {
            steps {
                echo 'Ejecutando pruebas unitarias...'
                sh 'docker run --rm ${IMAGE_NAME}:latest python -m pytest -v'
            }
        }

        stage('Analyze') {
            steps {
                echo 'Analisis estatico con SonarQube...'
                script {
                    def scannerHome = tool 'sonar-scanner'
                    withSonarQubeEnv('sonarqube') {
                        sh "${scannerHome}/bin/sonar-scanner"
                    }
                }
            }
        }

        stage('Security Test - Dependency-Check') {
            steps {
                echo 'Analisis de dependencias con OWASP Dependency-Check...'
                sh 'rm -rf libs && docker run --rm --volumes-from jenkins -w "$WORKSPACE" python:3.12-slim pip install --no-cache-dir -r requirements.txt --target libs'
                withCredentials([string(credentialsId: 'nvd-api-key', variable: 'NVD_KEY')]) {
                    dependencyCheck additionalArguments: "--scan libs --format HTML --format XML --prettyPrint --nvdApiKey ${NVD_KEY}", odcInstallation: 'dependency-check'
                }
                dependencyCheckPublisher pattern: 'dependency-check-report.xml'
            }
        }

        stage('Deploy') {
            steps {
                echo 'Desplegando en entorno de prueba...'
                sh '''
                    docker rm -f ${CONTAINER_NAME} || true
                    docker run -d --name ${CONTAINER_NAME} --network ${NETWORK} -p 5000:5000 ${IMAGE_NAME}:latest
                    sleep 5
                '''
            }
        }

        stage('Security Test - ZAP') {
            steps {
                echo 'Analisis dinamico con OWASP ZAP...'
                sh '''
                    docker rm -f zap-scan || true
                    docker run --name zap-scan --network ${NETWORK} -u root ghcr.io/zaproxy/zaproxy:stable zap-full-scan.py -t http://${CONTAINER_NAME}:5000 -r zap-report.html -m 2 -I || true
                    docker cp zap-scan:/zap/wrk/zap-report.html ./zap-report.html || true
                    docker rm -f zap-scan || true
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'dependency-check-report.html, zap-report.html', allowEmptyArchive: true
        }
    }
}
