pipeline{
  agent any{
    stages{
      stage("code"){
      steps{
        gitbranch: "main" , url: "URL"
      }
      }
      stage("CQA"){
        steps{
          def scannerHome = tool 'mysonar';
          withSonarQubeEnv('mysonar) {
            sh "${scannerHome}/bin/sonar-scanner"
        }
      }
      stages("qualitygates"){
        steps{
          waitForQualityGate abortPipeline: true, credentialsId: 'sonarqube-id'
        }
      stages("images"){
        steps{
          sh "docker build -t bakery ."
        }
      stages("scan"){
        steps{
          sh "trivy scan bakery>>bakery-report.txt"
        }
        stages("push"){
          steps{
            script{
              withDockerRegistry(credentialsId: 'dockerhub-id', url: 'https://index.docker.io/v1/') {
                sh 'docker tag bakery sruthikumari94/sweetcrumbs:latest'
                sh 'docker push sruthikumari94/sweetcrumbs:latest'
              }
            }
          }
        }
        stages(













              
            
