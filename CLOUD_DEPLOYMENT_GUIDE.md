# Cloud Deployment Guide: Forex Volatility Prediction Service

Complete instructions for deploying the Docker image to Azure, AWS, and Google Cloud Platform.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [AWS Deployment](#aws-deployment)
3. [Azure Deployment](#azure-deployment)
4. [Google Cloud Platform Deployment](#google-cloud-platform-deployment)
5. [Monitoring & Maintenance](#monitoring--maintenance)
6. [Cost Comparison](#cost-comparison)

---

## Prerequisites

Before deploying to any cloud provider, ensure you have:

✅ Docker image built locally:
```bash
docker build -t forex-predictor:latest .
```

✅ Cloud CLI tools installed:
- AWS: `aws-cli`
- Azure: `az` CLI
- GCP: `gcloud` CLI

✅ Container registry credentials configured

✅ Cloud provider account with billing enabled

---

## 🟠 AWS Deployment

### Option 1: AWS Elastic Container Service (ECS) - Recommended

#### Step 1: Create ECR Repository

```bash
# Set variables
AWS_REGION=us-east-1
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_REPO_NAME=forex-predictor

# Create ECR repository
aws ecr create-repository \
  --repository-name $ECR_REPO_NAME \
  --region $AWS_REGION

# Get ECR login token
aws ecr get-login-password --region $AWS_REGION | \
  docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
```

#### Step 2: Tag and Push Docker Image

```bash
# Tag image
docker tag forex-predictor:latest \
  $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/forex-predictor:latest

# Push to ECR
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/forex-predictor:latest
```

#### Step 3: Create ECS Cluster

```bash
# Create cluster
aws ecs create-cluster --cluster-name forex-cluster

# Create task definition (save as task-definition.json)
cat > task-definition.json << 'EOF'
{
  "family": "forex-predictor",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "forex-predictor",
      "image": "YOUR_ECR_URI:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/forex-predictor",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
EOF

# Replace YOUR_ECR_URI with actual ECR repository URI
# Register task definition
aws ecs register-task-definition --cli-input-json file://task-definition.json
```

#### Step 4: Create ECS Service

```bash
# Create CloudWatch log group
aws logs create-log-group --log-group-name /ecs/forex-predictor

# Get VPC and Subnet information
VPC_ID=$(aws ec2 describe-vpcs --filters "Name=isDefault,Values=true" --query 'Vpcs[0].VpcId' --output text)
SUBNET_ID=$(aws ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC_ID" --query 'Subnets[0].SubnetId' --output text)

# Create security group
SG_ID=$(aws ec2 create-security-group \
  --group-name forex-sg \
  --description "Security group for Forex Predictor" \
  --vpc-id $VPC_ID \
  --query 'GroupId' --output text)

# Allow inbound traffic on port 8000
aws ec2 authorize-security-group-ingress \
  --group-id $SG_ID \
  --protocol tcp \
  --port 8000 \
  --cidr 0.0.0.0/0

# Create service
aws ecs create-service \
  --cluster forex-cluster \
  --service-name forex-service \
  --task-definition forex-predictor \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[$SUBNET_ID],securityGroups=[$SG_ID],assignPublicIp=ENABLED}"
```

#### Step 5: Create Application Load Balancer (Optional)

```bash
# Create Application Load Balancer
ALB=$(aws elbv2 create-load-balancer \
  --name forex-alb \
  --subnets $SUBNET_ID \
  --security-groups $SG_ID \
  --scheme internet-facing \
  --type application \
  --query 'LoadBalancers[0].LoadBalancerArn' --output text)

# Create target group
TG=$(aws elbv2 create-target-group \
  --name forex-tg \
  --protocol HTTP \
  --port 8000 \
  --vpc-id $VPC_ID \
  --health-check-enabled \
  --health-check-path /health \
  --query 'TargetGroups[0].TargetGroupArn' --output text)

# Create listener
aws elbv2 create-listener \
  --load-balancer-arn $ALB \
  --protocol HTTP \
  --port 80 \
  --default-actions Type=forward,TargetGroupArn=$TG

echo "ALB DNS: $(aws elbv2 describe-load-balancers --load-balancer-arns $ALB --query 'LoadBalancers[0].DNSName' --output text)"
```

### Option 2: AWS App Runner (Simpler Alternative)

```bash
# Create App Runner service
aws apprunner create-service \
  --service-name forex-predictor \
  --source-configuration '{
    "ImageRepository": {
      "ImageIdentifier": "'"$AWS_ACCOUNT_ID"'.dkr.ecr.us-east-1.amazonaws.com/forex-predictor:latest",
      "ImageRepositoryType": "ECR",
      "ImageConfiguration": {
        "Port": "8000",
        "RuntimeEnvironmentVariables": {
          "PYTHONUNBUFFERED": "1"
        }
      }
    }
  }' \
  --instance-configuration 'CpuUnits=1024,MemoryUnits=2048'
```

### AWS Monitoring

```bash
# View logs
aws logs tail /ecs/forex-predictor --follow

# Monitor service
aws ecs describe-services --cluster forex-cluster --services forex-service

# Set up CloudWatch alarms
aws cloudwatch put-metric-alarm \
  --alarm-name forex-cpu-high \
  --alarm-description "Alert when CPU is high" \
  --metric-name CPUUtilization \
  --namespace AWS/ECS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold
```

---

## 🔵 Azure Deployment

### Option 1: Azure Container Instances (ACI) - Quickest

#### Step 1: Create Resource Group

```bash
# Set variables
AZURE_RESOURCE_GROUP=forex-rg
AZURE_LOCATION=eastus
AZURE_REGISTRY=forexpredictorregistry
AZURE_CONTAINER_NAME=forex-predictor

# Create resource group
az group create \
  --name $AZURE_RESOURCE_GROUP \
  --location $AZURE_LOCATION
```

#### Step 2: Create Azure Container Registry

```bash
# Create container registry
az acr create \
  --resource-group $AZURE_RESOURCE_GROUP \
  --name $AZURE_REGISTRY \
  --sku Basic

# Get registry login credentials
az acr credential show \
  --name $AZURE_REGISTRY \
  --query "passwords[0].value" --output tsv > acr_password.txt

AZURE_REGISTRY_URL=$(az acr show \
  --name $AZURE_REGISTRY \
  --query loginServer \
  --output tsv)

AZURE_REGISTRY_USER=$(az acr credential show \
  --name $AZURE_REGISTRY \
  --query "username" --output tsv)
```

#### Step 3: Push Docker Image to Azure

```bash
# Login to Azure Container Registry
az acr login --name $AZURE_REGISTRY

# Tag image
docker tag forex-predictor:latest $AZURE_REGISTRY_URL/forex-predictor:latest

# Push image
docker push $AZURE_REGISTRY_URL/forex-predictor:latest
```

#### Step 4: Deploy to Azure Container Instances

```bash
# Deploy container
az container create \
  --resource-group $AZURE_RESOURCE_GROUP \
  --name $AZURE_CONTAINER_NAME \
  --image $AZURE_REGISTRY_URL/forex-predictor:latest \
  --registry-login-server $AZURE_REGISTRY_URL \
  --registry-username $AZURE_REGISTRY_USER \
  --registry-password $(cat acr_password.txt) \
  --cpu 1 \
  --memory 2 \
  --ports 8000 \
  --protocol TCP \
  --restart-policy OnFailure \
  --environment-variables PYTHONUNBUFFERED=1

# Get container details
az container show \
  --resource-group $AZURE_RESOURCE_GROUP \
  --name $AZURE_CONTAINER_NAME \
  --query "{FQDN:ipAddress.fqdn, Port:ipAddress.ports[0].port}" \
  --output table
```

### Option 2: Azure Container Apps (Recommended for Production)

#### Step 1: Create Container Apps Environment

```bash
# Create environment
az containerapp env create \
  --name forex-env \
  --resource-group $AZURE_RESOURCE_GROUP \
  --location $AZURE_LOCATION

# Create Container App
az containerapp create \
  --name forex-predictor \
  --resource-group $AZURE_RESOURCE_GROUP \
  --environment forex-env \
  --image $AZURE_REGISTRY_URL/forex-predictor:latest \
  --registry-server $AZURE_REGISTRY_URL \
  --registry-username $AZURE_REGISTRY_USER \
  --registry-password $(cat acr_password.txt) \
  --target-port 8000 \
  --ingress external \
  --min-replicas 1 \
  --max-replicas 3 \
  --cpu 1 \
  --memory 2Gi \
  --environment-variables PYTHONUNBUFFERED=1

# Get the FQDN
az containerapp show \
  --name forex-predictor \
  --resource-group $AZURE_RESOURCE_GROUP \
  --query properties.configuration.ingress.fqdn \
  --output tsv
```

### Option 3: Azure Kubernetes Service (AKS)

```bash
# Create AKS cluster
az aks create \
  --resource-group $AZURE_RESOURCE_GROUP \
  --name forex-aks \
  --node-count 1 \
  --vm-set-type VirtualMachineScaleSets \
  --load-balancer-sku standard \
  --enable-managed-identity \
  --network-plugin azure \
  --network-policy azure

# Get credentials
az aks get-credentials \
  --resource-group $AZURE_RESOURCE_GROUP \
  --name forex-aks

# Create Kubernetes deployment (save as k8s-deployment.yaml)
cat > k8s-deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: forex-predictor
spec:
  replicas: 2
  selector:
    matchLabels:
      app: forex-predictor
  template:
    metadata:
      labels:
        app: forex-predictor
    spec:
      containers:
      - name: forex-predictor
        image: <AZURE_REGISTRY_URL>/forex-predictor:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            cpu: "500m"
            memory: "1Gi"
          limits:
            cpu: "1000m"
            memory: "2Gi"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: forex-service
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 8000
  selector:
    app: forex-predictor
EOF

# Apply deployment
kubectl apply -f k8s-deployment.yaml

# Get service details
kubectl get svc forex-service
```

### Azure Monitoring

```bash
# View container logs
az container logs \
  --resource-group $AZURE_RESOURCE_GROUP \
  --name $AZURE_CONTAINER_NAME

# Set up Application Insights
az monitor app-insights component create \
  --app forex-insights \
  --location $AZURE_LOCATION \
  --resource-group $AZURE_RESOURCE_GROUP
```

---

## 🟢 Google Cloud Platform Deployment

### Option 1: Cloud Run (Recommended for Simplicity)

#### Step 1: Set Up GCP Project

```bash
# Set variables
GCP_PROJECT_ID=your-project-id
GCP_REGION=us-central1
GCP_REGISTRY=gcr.io

# Set project
gcloud config set project $GCP_PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

#### Step 2: Push Image to Google Container Registry

```bash
# Configure Docker auth
gcloud auth configure-docker

# Tag image
docker tag forex-predictor:latest $GCP_REGISTRY/$GCP_PROJECT_ID/forex-predictor:latest

# Push image
docker push $GCP_REGISTRY/$GCP_PROJECT_ID/forex-predictor:latest
```

#### Step 3: Deploy to Cloud Run

```bash
# Deploy to Cloud Run
gcloud run deploy forex-predictor \
  --image $GCP_REGISTRY/$GCP_PROJECT_ID/forex-predictor:latest \
  --platform managed \
  --region $GCP_REGION \
  --memory 2Gi \
  --cpu 1 \
  --port 8000 \
  --allow-unauthenticated \
  --set-env-vars PYTHONUNBUFFERED=1 \
  --health-check-path=/health

# Get the service URL
gcloud run services describe forex-predictor \
  --region $GCP_REGION \
  --format 'value(status.url)'
```

#### Step 4: Set Up Auto-scaling (Optional)

```bash
# Update Cloud Run service with auto-scaling
gcloud run services update forex-predictor \
  --region $GCP_REGION \
  --min-instances 1 \
  --max-instances 5
```

### Option 2: Google Kubernetes Engine (GKE)

#### Step 1: Create GKE Cluster

```bash
# Create cluster
gcloud container clusters create forex-cluster \
  --region $GCP_REGION \
  --num-nodes 1 \
  --machine-type n1-standard-1 \
  --enable-autoscaling \
  --min-nodes 1 \
  --max-nodes 3

# Get credentials
gcloud container clusters get-credentials forex-cluster --region $GCP_REGION
```

#### Step 2: Deploy to GKE

```bash
# Create deployment (save as gke-deployment.yaml)
cat > gke-deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: forex-predictor
spec:
  replicas: 2
  selector:
    matchLabels:
      app: forex-predictor
  template:
    metadata:
      labels:
        app: forex-predictor
    spec:
      containers:
      - name: forex-predictor
        image: gcr.io/<GCP_PROJECT_ID>/forex-predictor:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            cpu: "500m"
            memory: "1Gi"
          limits:
            cpu: "1000m"
            memory: "2Gi"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: forex-service
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 8000
  selector:
    app: forex-predictor
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: forex-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: forex-predictor
  minReplicas: 1
  maxReplicas: 5
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 80
EOF

# Apply deployment
kubectl apply -f gke-deployment.yaml

# Get service details
kubectl get service forex-service
```

### Option 3: Compute Engine (Virtual Machines)

```bash
# Create instance
gcloud compute instances create forex-vm \
  --image-family=debian-11 \
  --image-project=debian-cloud \
  --machine-type=n1-standard-1 \
  --zone=us-central1-a \
  --scopes=cloud-platform \
  --metadata-from-file startup-script=startup-script.sh

# Create startup script (save as startup-script.sh)
cat > startup-script.sh << 'EOF'
#!/bin/bash
apt-get update
apt-get install -y docker.io

# Pull and run container
docker pull gcr.io/<GCP_PROJECT_ID>/forex-predictor:latest
docker run -d -p 8000:8000 gcr.io/<GCP_PROJECT_ID>/forex-predictor:latest
EOF
```

### GCP Monitoring

```bash
# View Cloud Run logs
gcloud run logs read forex-predictor --region $GCP_REGION

# Create uptime check
gcloud monitoring uptime-checks create \
  --display-name "Forex Predictor Health" \
  --resource-type uptime-url \
  --monitored-resource display_name="Forex Service"

# Create alert policy
gcloud alpha monitoring policies create \
  --notification-channels <CHANNEL_ID> \
  --display-name "Forex CPU Alert"
```

---

## 📊 Monitoring & Maintenance

### Common Monitoring Tasks

#### Check Service Status

**AWS:**
```bash
aws ecs describe-services --cluster forex-cluster --services forex-service
```

**Azure:**
```bash
az container show --resource-group $AZURE_RESOURCE_GROUP --name $AZURE_CONTAINER_NAME
```

**GCP:**
```bash
gcloud run services describe forex-predictor --region $GCP_REGION
```

#### View Logs

**AWS:**
```bash
aws logs tail /ecs/forex-predictor --follow
```

**Azure:**
```bash
az container logs --resource-group $AZURE_RESOURCE_GROUP --name $AZURE_CONTAINER_NAME
```

**GCP:**
```bash
gcloud run logs read forex-predictor --region $GCP_REGION --limit 50
```

#### Scaling

**AWS ECS:**
```bash
aws ecs update-service --cluster forex-cluster --service forex-service --desired-count 3
```

**Azure Container Apps:**
```bash
az containerapp update --name forex-predictor --resource-group $AZURE_RESOURCE_GROUP --max-replicas 5
```

**GCP Cloud Run:**
```bash
gcloud run services update forex-predictor --region $GCP_REGION --max-instances 5
```

### Health Checks

All services should monitor the `/health` endpoint:

```bash
# Test from local machine
curl https://<SERVICE_URL>/health
```

---

## 💰 Cost Comparison

### Monthly Estimate (as of January 2026)

| Component | AWS | Azure | GCP |
|-----------|-----|-------|-----|
| **Compute** | ECS Fargate: ~$30 | Container Apps: ~$20 | Cloud Run: ~$10 |
| **Storage** | ECR: ~$0.10/GB | ACR: ~$5 | GCR: ~$0.026/GB |
| **Data Transfer** | ~$0.02/GB | ~$0.02/GB | ~$0.01/GB |
| **Monitoring** | ~$5-10 | ~$5-10 | ~$0-10 |
| **Load Balancer** | ~$16 | ~$10 | Included |
| **Total (Minimal)** | **~$51-56** | **~$40-45** | **~$10-20** |

### Recommendations by Use Case

- **Development/Testing**: GCP Cloud Run (pay-per-use)
- **Production (Low Traffic)**: Azure Container Apps
- **Production (High Traffic)**: AWS ECS with ALB
- **Complex Orchestration**: All three offer Kubernetes

---

## 🔐 Security Best Practices for Cloud Deployment

### 1. Credentials Management

**AWS:**
```bash
# Use IAM roles instead of access keys
# Never hardcode credentials in Docker image
```

**Azure:**
```bash
# Use Managed Identity
az containerapp update --name forex-predictor \
  --resource-group $AZURE_RESOURCE_GROUP \
  --system-assigned
```

**GCP:**
```bash
# Use service accounts
gcloud iam service-accounts create forex-service-account
gcloud run services add-iam-policy-binding forex-predictor \
  --service-account-email forex-service-account@PROJECT_ID.iam.gserviceaccount.com \
  --member serviceAccount:forex-service-account@PROJECT_ID.iam.gserviceaccount.com \
  --role roles/run.invoker
```

### 2. Network Security

- Enable HTTPS/TLS for all endpoints
- Use private subnets where possible
- Implement firewall rules
- Use VPN for admin access

### 3. Image Security

- Use minimal base images (python:3.12-slim)
- Scan images for vulnerabilities
- Use image signing
- Implement image policies

---

## 📝 Post-Deployment Checklist

- [ ] Service is running and healthy
- [ ] `/health` endpoint returns success
- [ ] API documentation available at `/docs`
- [ ] Monitoring and alerts configured
- [ ] Logs are being collected
- [ ] Auto-scaling policies set
- [ ] Backup/disaster recovery plan documented
- [ ] Cost monitoring enabled
- [ ] Security audit completed
- [ ] SSL/TLS certificate installed

---

## 🆘 Troubleshooting

### Service Won't Start

**Check logs:**
```bash
# AWS
aws logs tail /ecs/forex-predictor --follow

# Azure
az container logs --resource-group $AZURE_RESOURCE_GROUP --name $AZURE_CONTAINER_NAME

# GCP
gcloud run logs read forex-predictor --region $GCP_REGION
```

### Out of Memory

Increase memory allocation and restart:

**AWS:** Update task definition
**Azure:** Update container instance
**GCP:** Update Cloud Run service

### High Latency

- Check network latency to container region
- Increase number of replicas
- Enable caching if applicable

### Authentication Issues

Verify:
- Container registry credentials
- Service account permissions
- Network security groups/firewall rules

---

## 📞 Support & Resources

**AWS:**
- [ECS Documentation](https://docs.aws.amazon.com/ecs/)
- [App Runner Documentation](https://docs.aws.amazon.com/apprunner/)
- [AWS Support Center](https://console.aws.amazon.com/support/)

**Azure:**
- [Container Instances Documentation](https://docs.microsoft.com/azure/container-instances/)
- [Container Apps Documentation](https://docs.microsoft.com/azure/container-apps/)
- [AKS Documentation](https://docs.microsoft.com/azure/aks/)

**GCP:**
- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [GKE Documentation](https://cloud.google.com/kubernetes-engine/docs)
- [Cloud Console](https://console.cloud.google.com/)

---

**Last Updated**: January 21, 2026  
**Version**: 1.0  
**Status**: Ready for Deployment
