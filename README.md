# FarAlpha Kubernetes Assignment

## Project Overview

This project demonstrates containerization and deployment of a Flask-based REST API with MongoDB as the database, using Docker and Kubernetes (Minikube).

The application supports inserting and retrieving JSON data, database health monitoring, persistent database storage, and horizontal pod autoscaling.

## Technology Stack

- Python 3.12
- Flask
- PyMongo
- MongoDB 7
- Docker
- Kubernetes
- Minikube
- Gunicorn
- Kubernetes ConfigMaps and Secrets
- Persistent Volumes and Persistent Volume Claims
- Horizontal Pod Autoscaler (HPA)

## Project Structure

```text
faralpha-kubernetes-assignment/
│
├── app/
│   ├── app.py
│   └── requirements.txt
│
├── k8s/
│   ├── configmap.yaml
│   ├── secret.example.yaml
│   ├── mongodb-init.yaml
│   ├── mongodb-pv.yaml
│   ├── mongodb-pvc.yaml
│   ├── mongodb-service.yaml
│   ├── mongodb-statefulset.yaml
│   ├── flask-deployment.yaml
│   ├── flask-service.yaml
│   └── flask-hpa.yaml
│
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

The real `k8s/secret.yaml` file is maintained locally and excluded from Git.

## Application API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message and current UTC time |
| GET | `/health` | Flask and MongoDB health check |
| POST | `/data` | Insert a JSON document |
| GET | `/data` | Retrieve stored documents |

### Example POST Request

```json
{
  "name": "FarAlpha Test",
  "project": "Kubernetes Assignment"
}
```

## Docker Configuration

Build the Docker image:

```powershell
docker build -t faralpha-flask:1.0 .
```

Verify:

```powershell
docker images
```

Load images into Minikube:

```powershell
minikube image load faralpha-flask:1.0
minikube image load mongo:7
```

## Kubernetes Architecture

### Flask Deployment

- Deployment name: `flask-app`
- Initial replicas: 2
- Container port: 5000
- Image: `faralpha-flask:1.0`
- Readiness and liveness probes configured

### MongoDB StatefulSet

- StatefulSet name: `mongodb`
- Replicas: 1
- Container port: 27017
- Authentication enabled
- Application database: `flask_db`
- Application user: `flaskuser`
- Persistent storage mounted at `/data/db`

### Persistent Storage

A Persistent Volume (PV) and Persistent Volume Claim (PVC) provide MongoDB storage.

| Parameter | Configuration |
|---|---|
| Storage capacity | 1 GiB |
| Access mode | ReadWriteOnce |
| Storage class | manual |
| Reclaim policy | Retain |

The PV uses Minikube hostPath storage and is intended for local development.

### Kubernetes Services

| Service | Type | Port |
|---|---|---|
| mongodb | Headless ClusterIP | 27017 |
| flask-service | NodePort | 5000 |
| Flask NodePort | External node port | 30080 |

### Kubernetes DNS Resolution

Flask communicates with MongoDB through its Kubernetes Service name:

```text
mongodb:27017
```

Kubernetes DNS resolves this Service name to the MongoDB Service endpoint. This avoids hardcoding Pod IP addresses and allows the application to communicate with MongoDB when Pods are recreated.

## Horizontal Pod Autoscaler

The Flask Deployment uses Kubernetes Horizontal Pod Autoscaler (autoscaling/v2).

| Parameter | Value |
|---|---|
| Minimum replicas | 2 |
| Maximum replicas | 5 |
| CPU utilization target | 70% |
| Scaling target | flask-app Deployment |

The HPA uses CPU resource metrics provided by metrics-server.

Enable metrics-server:

```powershell
minikube addons enable metrics-server
```

Apply the HPA:

```powershell
minikube kubectl -- apply -f k8s/flask-hpa.yaml
```

Verify:

```powershell
minikube kubectl -- get hpa
```

## Resource Requests and Limits

### Flask Container

| Resource | Request | Limit |
|---|---:|---:|
| CPU | 200m | 500m |
| Memory | 250Mi | 512Mi |

### MongoDB Container

| Resource | Request | Limit |
|---|---:|---:|
| CPU | 200m | 500m |
| Memory | 250Mi | 500Mi |

These values define the minimum scheduling requirements and maximum resource consumption configured for each container.

## Deployment Instructions

Start Minikube:

```powershell
minikube start --driver=docker
```

Apply Kubernetes configurations from the project root.

First, create the Secret locally with your own credentials. Do not commit the real Secret.

```powershell
minikube kubectl -- apply -f k8s/secret.yaml
minikube kubectl -- apply -f k8s/configmap.yaml
minikube kubectl -- apply -f k8s/mongodb-init.yaml
minikube kubectl -- apply -f k8s/mongodb-pv.yaml
minikube kubectl -- apply -f k8s/mongodb-pvc.yaml
minikube kubectl -- apply -f k8s/mongodb-service.yaml
minikube kubectl -- apply -f k8s/mongodb-statefulset.yaml
```

Wait for MongoDB:

```powershell
minikube kubectl -- rollout status statefulset/mongodb
```

Deploy Flask:

```powershell
minikube kubectl -- apply -f k8s/flask-deployment.yaml
minikube kubectl -- apply -f k8s/flask-service.yaml
minikube kubectl -- apply -f k8s/flask-hpa.yaml
```

Wait for Flask:

```powershell
minikube kubectl -- rollout status deployment/flask-app
```

**Note:** Apply the individual configuration files as shown. Do not blindly apply the entire `k8s` directory because it also contains `secret.example.yaml`, which is only a template.

## Verification Commands

Check Pods:

```powershell
minikube kubectl -- get pods
```

Check Deployments:

```powershell
minikube kubectl -- get deployments
```

Check Services:

```powershell
minikube kubectl -- get services
```

Check persistent storage:

```powershell
minikube kubectl -- get pv,pvc
```

Check autoscaling:

```powershell
minikube kubectl -- get hpa
```

Check CPU and memory metrics:

```powershell
minikube kubectl -- top pods
```

## Testing and Validation

The following tests have been performed during development:

- Flask homepage and health endpoint testing.
- MongoDB authenticated connection testing.
- POST and GET API testing.
- Docker image creation and container integration testing.
- MongoDB StatefulSet deployment.
- Flask Deployment with two replicas.
- Persistent Volume and Persistent Volume Claim binding.
- MongoDB application-user and administrator authentication.
- HPA scale-up from two to four Flask replicas under generated traffic.
- HPA scale-down from four to two replicas after stopping generated traffic.
- Insertion and retrieval of test data through the Kubernetes Flask Service.

Additional final verification should confirm MongoDB data availability after a Pod restart and Kubernetes DNS resolution.

## Security

- MongoDB credentials are stored using Kubernetes Secrets.
- Public repositories must not contain the actual `secret.yaml`.
- `secret.example.yaml` contains placeholder values for reference.
- `.gitignore` excludes sensitive credentials.
- MongoDB application access is limited to the `readWrite` role on `flask_db`.

## Design Choices

**MongoDB StatefulSet:** Used because MongoDB is a stateful workload requiring stable identity and persistent storage.

**Persistent Volume and Claim:** Used to retain database data independently of the MongoDB Pod lifecycle.

**Flask Deployment:** Used for stateless application replicas and rolling updates.

**Kubernetes Services:** Provide stable communication between Flask and MongoDB and expose Flask through NodePort.

**ConfigMap and Secret:** Separate non-sensitive configuration from authentication credentials.

**Horizontal Pod Autoscaler:** Automatically adjusts Flask replicas based on average CPU utilization.

## Future Improvements

- Use a managed MongoDB service or production-grade database replication.
- Use an external container registry for image distribution.
- Implement MongoDB backup and recovery.
- Add TLS and stronger production secret management.
- Add application logging and monitoring.
- Use a production-grade persistent storage solution.

## Conclusion

This project demonstrates the deployment of a containerized Flask and MongoDB application on Kubernetes using Minikube, including persistent storage, authenticated database access, service discovery, resource management and horizontal autoscaling.
