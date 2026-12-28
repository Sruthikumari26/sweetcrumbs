pipeline{
  agent any
    stages{
      stage("code"){
          steps{
              git branch: "main" , url: "https://github.com/Sruthikumari26/sweetcrumbs.git"
          }
      }
      stage("CQA"){
        steps{
            script{
                def scannerHome = tool 'mysonar';
                withSonarQubeEnv('mysonar') {
                sh "${scannerHome}/bin/sonar-scanner"
                }
            }
        }
      }
      stage("qualitygates"){
        steps{
          waitForQualityGate abortPipeline: true
        }
      }
      stage("images"){
        steps{
          sh "docker build -t cartservice:latest ./services/cart-service"
          sh "docker build -t orderservice:latest ./services/order-service"
          sh "docker build -t productservice:latest ./services/product-service"
          sh "docker build -t bakery:latest ./frontend"
        }
      }
      stage("scan"){
        steps{
          sh "trivy image cartservice:latest>>cartservice-report.txt"
          sh "trivy image productservice:latest>>productservice-report.txt"
          sh "trivy image orderservice:latest>>orderservice-report.txt"
          sh "trivy image bakery:latest>>bakery-report.txt"
        }
      }
      stage("push"){
          steps{
            script{
              withDockerRegistry(credentialsId: 'dockerhub-id', url: 'https://index.docker.io/v1/') {
                sh 'docker tag cartservice:latest sruthikumari94/cart-service:sweetcrumbs'
                sh 'docker push sruthikumari94/cart-service:sweetcrumbs'
                sh 'docker tag productservice:latest sruthikumari94/product-service:sweetcrumbs'
                sh 'docker push sruthikumari94/product-service:sweetcrumbs'
                sh 'docker tag orderservice:latest sruthikumari94/order-service:sweetcrumbs'
                sh 'docker push sruthikumari94/order-service:sweetcrumbs'
                sh 'docker tag bakery:latest sruthikumari94/sweetcrumbs:latest'
                sh 'docker push sruthikumari94/sweetcrumbs:latest'
              }
            }
          }
        }
        stage("deploy to k8s"){
            steps{
                sh ''' aws eks update-kubeconfig --name EKS-1 --region ap-southeast-2 
                kubectl apply -f k8s/ '''
            }
        }
        stage("verifying deployment"){
            steps{
                sh ''' kubectl get deployments -n webapps
                       kubectl get svc -n webapps
                       kubectl get pods -n webapps '''
            }
        }
    }
}
