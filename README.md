# End-to-End Real-Time ML Pipeline with MLOps on AWS + Kubernetes

Day 1 deliverable:

- Terraform AWS foundation
- EKS cluster
- ECR repository
- Kinesis stream
- S3 bucket
- FastAPI inference service
- Docker image
- Kubernetes Deployment, Service, HPA
- Unit tests and smoke-test commands

## Day 1 Execution

### 1. Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

### 2. Run API locally

```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features":[1.2, 2.3, 3.1, 0.8]}'
```

### 3. Build Docker image

```bash
docker build -t mlops-inference-api:day1 .
docker run -p 8000:8000 mlops-inference-api:day1
```

### 4. Terraform

```bash
cd terraform
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out tfplan
terraform apply tfplan
```

### 5. Connect kubectl

```bash
aws eks update-kubeconfig --region us-east-1 --name mlops-realtime-eks
kubectl get nodes
```

### 6. Push Docker image to ECR

```bash
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
AWS_REGION=us-east-1
ECR_REPO=mlops-inference-api

aws ecr get-login-password --region $AWS_REGION | \
docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

docker tag mlops-inference-api:day1 $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO:day1
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO:day1
```

### 7. Deploy to Kubernetes

Edit `k8s/deployment.yaml` and replace:

```text
ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/mlops-inference-api:day1
```

Then:

```bash
kubectl apply -f k8s/
kubectl get pods
kubectl get svc
kubectl get hpa
```

### 8. Smoke test

```bash
kubectl port-forward svc/mlops-inference-api 8080:80
curl http://localhost:8080/health
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"features":[1.2,2.3,3.1,0.8]}'
```

## Day 1 Exit Criteria

- `pytest -q` passes
- `terraform validate` passes
- EKS nodes are Ready
- API Docker image builds
- Kubernetes pods are Running
- `/health` returns healthy
- `/predict` returns prediction
- HPA exists with min 2 and max 15 pods
