# FarAlpha Kubernetes Assignment

## Project Overview

This project demonstrates the containerization and deployment of a Flask-based REST API with MongoDB as the database, using Docker and Kubernetes (Minikube).

The application supports inserting and retrieving JSON data, database health monitoring, persistent database storage, and horizontal pod autoscaling.

## Technology Stack

- Python 3.12
- Flask
- PyMongo
- MongoDB 7
- Docker
- Docker Hub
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
├── submission-evidence/
│
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

The actual `k8s/secret.yaml` file is maintained locally and excluded from GitHub to protect database credentials. Only `secret.example.yaml` with placeholder values is included in the repository.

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

### Build the Docker Image

```powershell
docker build -t faralpha-flask:1.0 .
```

Verify the image:

```powershell
docker images
```

### Docker Hub Image

The Flask application image is published on Docker Hub.

**Public Repository:**

https://hub.docker.com/r/myselfalpha1/faralpha-flask

**Docker Image:**

`myselfalpha1/faralpha-flask:1.0`

### Build, Tag and Push the Image

```powershell
docker build -t faralpha-flask:1.0 .
docker login
docker tag faralpha-flask:1.0 myselfalpha1/faralpha-flask:1.0
docker push myselfalpha1/faralpha-flask:1.0
```

The image is publicly available and can be pulled by Kubernetes during deployment.

## Kubernetes Architecture

### Flask Deployment

- Deployment name: `flask-app`
- Initial replicas: 2
- Container port: 5000
- Docker image: `myselfalpha1/faralpha-flask:1.0`
- Image pull policy: `Always`
- Readiness and liveness probes configured
- CPU and memory requests and limits configured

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

The PV uses Minikube hostPath storage. This configuration is intended for local development and testing rather than production environments.

### Kubernetes Services

| Service | Type | Port |
|---|---|---|
| mongodb | Headless ClusterIP | 27017 |
| flask-service | NodePort | 5000 |
| Flask NodePort | External node port | 30080 |

## Kubernetes DNS Resolution

Flask communicates with MongoDB using its Kubernetes Service name:

```text
mongodb:27017
```

Kubernetes DNS resolves the service name within the cluster. Since MongoDB uses a headless Service, DNS resolves the service to the IP address of its associated Pod rather than to a virtual ClusterIP.

The full DNS name within the default namespace is:

```text
mongodb.default.svc.cluster.local
```

Using Kubernetes DNS instead of hardcoding Pod IP addresses allows the application to communicate with MongoDB even when its Pod is recreated and receives a different IP address.

### DNS and Connectivity Verification

The following commands can be used to verify DNS resolution and connectivity from a Flask Pod:

```powershell
minikube kubectl -- exec deployment/flask-app -- python -c "import socket; print(socket.gethostbyname('mongodb'))"
```

Test MongoDB TCP connectivity:

```powershell
minikube kubectl -- exec deployment/flask-app -- python -c "import socket; socket.create_connection(('mongodb',27017),5); print('MongoDB connection successful')"
```

## Horizontal Pod Autoscaler (HPA)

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

Resource requests define the minimum resources Kubernetes uses when scheduling a container. Resource limits define the maximum CPU and memory a container can consume.

### Flask Container

| Resource | Request | Limit |
|---|---:|---:|
| CPU | 200m | 500m |
| Memory | 250Mi | 500Mi |

### MongoDB Container

| Resource | Request | Limit |
|---|---:|---:|
| CPU | 200m | 500m |
| Memory | 250Mi | 500Mi |

These configurations help ensure predictable resource allocation and prevent containers from consuming excessive cluster resources.

## Deployment Instructions

### Prerequisites

- Docker Desktop installed and running
- Minikube installed
- kubectl installed
- Docker Hub account

### Step 1: Start Minikube

```powershell
minikube start --driver=docker
```

### Step 2: Prepare Kubernetes Secrets

Create the local `k8s/secret.yaml` using the structure in `k8s/secret.example.yaml`.

Replace the placeholder credentials with your own credentials. Do not commit the actual Secret file to GitHub.

Apply it:

```powershell
minikube kubectl -- apply -f k8s/secret.yaml
```

### Step 3: Deploy MongoDB

Apply the MongoDB configuration files:

```powershell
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

### Step 4: Deploy Flask

The Flask image is pulled from the public Docker Hub repository using the image reference in `k8s/flask-deployment.yaml`.

Apply the Flask Deployment:

```powershell
minikube kubectl -- apply -f k8s/flask-deployment.yaml
```

Apply the Service and HPA:

```powershell
minikube kubectl -- apply -f k8s/flask-service.yaml
minikube kubectl -- apply -f k8s/flask-hpa.yaml
```

Wait for Flask:

```powershell
minikube kubectl -- rollout status deployment/flask-app
```

### Step 5: Access the Flask Application

Forward the Flask Service to the local machine:

```powershell
minikube kubectl -- port-forward service/flask-service 8081:5000
```

Open the following URL:

```text
http://localhost:8081
```

Health check:

```text
http://localhost:8081/health
```

### Step 6: Verify Kubernetes Resources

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

**Note:** Apply the individual configuration files as shown. Do not blindly apply the entire `k8s` directory because it also contains `secret.example.yaml`, which is only a template.

## Testing and Validation

The following tests were performed during development:

- Flask homepage and health endpoint testing.
- MongoDB authenticated connection testing.
- POST and GET API testing.
- Docker image creation and container integration testing.
- Docker Hub image publication.
- Kubernetes deployment using the public Docker Hub image.
- MongoDB StatefulSet deployment.
- Flask Deployment with two initial replicas.
- Persistent Volume and Persistent Volume Claim binding.
- MongoDB application-user and administrator authentication.
- Kubernetes DNS resolution and MongoDB service connectivity checks.
- HPA scale-up from two to four Flask replicas under generated HTTP traffic.
- HPA scale-down from four to two replicas after stopping the load generator.
- Insertion and retrieval of test data through the Kubernetes Flask Service.

### Database Persistence Testing

To verify data persistence, a test document was inserted into MongoDB through the Flask API.

**Test document:**

```json
{
  "name": "Persistence Test",
  "project": "FarAlpha Kubernetes"
}
```

The following steps were performed:

1. Retrieved the test document before restarting MongoDB.
2. Deleted the MongoDB Pod using:

   ```powershell
   minikube kubectl -- delete pod mongodb-0
   ```

3. Waited for Kubernetes to recreate the MongoDB Pod and reach the Ready state.
4. Retrieved the same document again through the Flask `/data` endpoint.

**Result:** The same document was successfully retrieved after the MongoDB Pod restarted, with its original timestamp. This confirms that the data persisted across the Pod restart while the PersistentVolume and PersistentVolumeClaim remained intact.

### Horizontal Pod Autoscaling Testing

The HPA was tested using a load generator that sent repeated HTTP requests to the Flask Service.

**Configuration:**

- Minimum replicas: 2
- Maximum replicas: 5
- Target CPU utilization: 70%

**Observed results:**

1. The Flask Deployment initially ran with two replicas.
2. HTTP traffic was generated using a load generator.
3. The HPA increased the Flask replicas from two to four.
4. The load generator was stopped.
5. The HPA scaled the replicas back down to two.

**Result:** The Horizontal Pod Autoscaler demonstrated both scale-up and scale-down behavior under the tested load.

## Submission Evidence

The following screenshots document the deployment, Docker Hub publication, health check, and database persistence tests.

## Submission Evidence

### Kubernetes Deployment

[![Kubernetes Deployment](Kubernetes%20deployment.png)](Kubernetes%20deployment.png)

### Database Health Check

[![Database Health Check](Database%20health%20check.png)](Database%20health%20check.png)

### Docker Hub Repository

[![Docker Hub](Docker%20Hub.png)](Docker%20Hub.png)

### Database Before MongoDB Restart

[![Before Restart](data-before-restart.png)](data-before-restart.png)

### Database After MongoDB Restart

[![After Restart](data-after-restart.png)](data-after-restart.png)

Additional HPA scale-up and scale-down screenshots should be included in this folder as supporting evidence.

## Security

- MongoDB credentials are stored using Kubernetes Secrets.
- The actual `secret.yaml` file is excluded from GitHub.
- `secret.example.yaml` contains placeholder values for reference.
- `.gitignore` excludes sensitive credentials.
- MongoDB application access is limited to the `readWrite` role on `flask_db`.
- The Docker Hub Flask image is publicly accessible and does not contain Kubernetes Secret values.

## Design Choices and Alternatives Considered

### MongoDB StatefulSet

A StatefulSet was selected because MongoDB is a stateful workload that benefits from stable network identity and persistent storage.

**Alternative considered:** A Deployment could run MongoDB, but a StatefulSet provides more appropriate identity and storage management for a stateful application.

### Persistent Volume and Persistent Volume Claim

A PV and PVC were used to retain database data independently of the MongoDB Pod lifecycle.

**Alternative considered:** Ephemeral container storage would be simpler, but data could be lost when the Pod is recreated. Persistent storage was therefore selected.

### Flask Deployment

A Deployment was selected for Flask because the API application is stateless and can run multiple interchangeable replicas.

**Alternative considered:** A StatefulSet was unnecessary for the Flask application because it does not require stable Pod identity or individual persistent storage.

### Kubernetes Services

A headless Service was used for MongoDB, while a NodePort Service exposes Flask for local testing.

**Alternative considered:** An Ingress could provide HTTP routing, but NodePort and port-forwarding are simpler for this Minikube assignment.

### ConfigMap and Secret

ConfigMaps store non-sensitive configuration, while Secrets store database authentication credentials.

**Alternative considered:** Hardcoding the connection details in application code or YAML would make configuration less flexible and expose sensitive information.

### Horizontal Pod Autoscaler

CPU-based HPA was selected to demonstrate automatic adjustment of Flask replicas based on resource utilization.

**Alternative considered:** Manual scaling would require an administrator to change replica counts and would not provide automatic scaling in response to load.

### Minikube hostPath Storage

A hostPath-backed Persistent Volume was used because the assignment runs on a local Minikube cluster.

**Alternative considered:** A cloud-based persistent disk would be more appropriate for a production cluster but is unnecessary for this local development environment.

## Future Improvements

- Use a managed MongoDB service or production-grade database replication.
- Use production-grade persistent storage.
- Implement MongoDB backup and recovery.
- Add TLS and stronger production Secret management.
- Add application logging and monitoring.
- Configure an Ingress for production-style HTTP routing.
- Explore custom metrics-based autoscaling.

## Conclusion

This project demonstrates the deployment of a containerized Flask and MongoDB application on Kubernetes using Minikube. It includes Docker image publication through Docker Hub, authenticated database access, persistent storage, Kubernetes service discovery, resource management, and horizontal pod autoscaling.

The database persistence test confirmed that stored data remains available after a MongoDB Pod restart, and the HPA testing demonstrated automatic scaling under generated traffic.
