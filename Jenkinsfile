pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    environment {
        AWS_REGION = 'ap-southeast-2'
        AWS_ACCOUNT_ID = '373760245544'

        ECR_REPO = 'python-demo-app'

        ECS_CLUSTER = 'python-demo-cluster'
        ECS_SERVICE = 'python-demo-service'

        TASK_FAMILY = 'python-demo-task'
        CONTAINER_NAME = 'Main'

        LOG_GROUP = '/ecs/python-demo-task'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Python Version') {
            steps {
                sh 'python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    set -e

                    python3 -m venv ci-venv

                    ci-venv/bin/python -m pip install \
                      -r requirements.txt
                '''
            }
        }

        stage('Python Validation') {
            steps {
                sh '''
                    set -e

                    ci-venv/bin/python -m py_compile app.py
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    set -e

                    docker build \
                      -t python-demo-app:${BUILD_NUMBER} .
                '''
            }
        }

        stage('Push to ECR') {
            steps {
                sh '''
                    set -e

                    ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
                    IMAGE_URI="${ECR_REGISTRY}/${ECR_REPO}:${BUILD_NUMBER}"

                    aws ecr get-login-password \
                      --region "$AWS_REGION" | \
                    docker login \
                      --username AWS \
                      --password-stdin "$ECR_REGISTRY"

                    docker tag \
                      python-demo-app:${BUILD_NUMBER} \
                      "$IMAGE_URI"

                    docker push "$IMAGE_URI"

                    echo "Image pushed: $IMAGE_URI"
                '''
            }
        }

        stage('Deploy to ECS') {
            steps {
                sh '''
                    set -e

                    ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
                    IMAGE_URI="${ECR_REGISTRY}/${ECR_REPO}:${BUILD_NUMBER}"

                    aws ecs describe-task-definition \
                      --task-definition "$TASK_FAMILY" \
                      --region "$AWS_REGION" \
                      --query taskDefinition \
                      --output json > current-task.json

                    python3 - "$IMAGE_URI" "$CONTAINER_NAME" "$LOG_GROUP" "$AWS_REGION" <<'PY'
import json
import sys

image_uri = sys.argv[1]
container_name = sys.argv[2]
log_group = sys.argv[3]
region = sys.argv[4]

with open("current-task.json") as f:
    task = json.load(f)

for key in [
    "taskDefinitionArn",
    "revision",
    "status",
    "requiresAttributes",
    "compatibilities",
    "registeredAt",
    "registeredBy",
    "deregisteredAt"
]:
    task.pop(key, None)

found = False

for container in task["containerDefinitions"]:
    if container["name"] == container_name:
        container["image"] = image_uri

        container["logConfiguration"] = {
            "logDriver": "awslogs",
            "options": {
                "awslogs-group": log_group,
                "awslogs-region": region,
                "awslogs-stream-prefix": "ecs"
            }
        }

        found = True

if not found:
    raise SystemExit(
        "Container name not found in ECS task definition"
    )

with open("new-task.json", "w") as f:
    json.dump(task, f)
PY

                    TASK_ARN=$(aws ecs register-task-definition \
                      --cli-input-json file://new-task.json \
                      --region "$AWS_REGION" \
                      --query 'taskDefinition.taskDefinitionArn' \
                      --output text)

                    echo "Registered task definition: $TASK_ARN"

                    aws ecs update-service \
                      --cluster "$ECS_CLUSTER" \
                      --service "$ECS_SERVICE" \
                      --task-definition "$TASK_ARN" \
                      --region "$AWS_REGION"

                    aws ecs wait services-stable \
                      --cluster "$ECS_CLUSTER" \
                      --services "$ECS_SERVICE" \
                      --region "$AWS_REGION"

                    echo "ECS deployment completed"
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    set -e

                    aws ecs describe-services \
                      --cluster "$ECS_CLUSTER" \
                      --services "$ECS_SERVICE" \
                      --region "$AWS_REGION" \
                      --query 'services[0].[status,runningCount,desiredCount,taskDefinition]' \
                      --output table
                '''
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Docker image pushed to ECR and ECS deployment completed.'
        }

        failure {
            echo 'FAILED: Check Jenkins console output.'
        }
    }
}
