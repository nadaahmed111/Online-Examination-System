# Online Examination System (OES)
## Kubernetes Deployment Documentation

**Course:** CET322 - Cloud Computing  
**Phase:** Phase II  
**Date:** December 15, 2026  
**Deployment Model:** Two-node Kubernetes Cluster

## 1. Overview

The Online Examination System is deployed using Kubernetes
to demonstrate application scalability, automated recovery,
persistent database storage, and cross-node communication.

The deployment separates the application and database
workloads across two virtual machines.

## 2. Infrastructure

| Specification | VM1 | VM2 |
|---|---|---|
| Hostname | examrush-vm | oes-db-vm |
| Role | Control Plane and Application | Database Worker |
| IP Address | 192.168.37.138 | 192.168.37.136 |
| Operating System | Ubuntu 26.04.1 LTS | Ubuntu 26.04.1 LTS |
| Allocated RAM | 4 GB | 4 GB |
| CPU | 2 vCPUs | 2 vCPUs |
| Network | VMware NAT | VMware NAT |
| Kubernetes | v1.35.12 | v1.35.12 |
| Container Runtime | containerd 2.2.2 | containerd 2.2.2 |

Both nodes belong to the same kubeadm Kubernetes cluster.

Calico provides container networking and network policy support.

## 3. System Architecture

```mermaid
flowchart TD
    U[User Browser] --> S[NodePort Service 30080]

    subgraph VM1[VM1 - Control Plane and Application]
        S --> A1[Application Pod 1]
        S --> A2[Application Pod 2]
        C[ConfigMaps and Secrets] --> A1
        C --> A2
    end

    subgraph VM2[VM2 - Database Worker]
        DS[Database ClusterIP Service]
        DS --> DB[PostgreSQL StatefulSet]
        DB --> PVC[Persistent Volume Claim]
        PVC --> PV[Local Persistent Volume 2 GiB]
    end

    A1 --> DS
    A2 --> DS
    A1 --> AI[Gemini API]
    A2 --> AI
```

The application uses Flask and Gunicorn.
PostgreSQL 18 provides persistent database storage.

The AI assistant is integrated into the application backend
and does not require a separate virtual machine.

## 4. Kubernetes Components

| Component | Name | Configuration |
|---|---|---|
| Namespace | examrush | Project isolation |
| Deployment | examrush-app | 2 replicas |
| StatefulSet | examrush-db | 1 replica |
| Application Service | examrush-app | NodePort 30080 |
| Database Service | examrush-db | ClusterIP 5432 |
| Persistent Volume | examrush-db-local | 2 GiB |
| Persistent Volume Claim | examrush-db-data | ReadWriteOnce |
| NetworkPolicy | examrush-db-isolation | Database access restriction |

Node labels and node selectors control workload placement.

The application runs on the node labeled workload=app.
The database runs on the node labeled workload=database.

A targeted toleration allows the application to run
on the control-plane node.

## 5. Configuration Management

ConfigMaps store non-sensitive application and database settings.

- examrush-app-config
- examrush-app-db-config
- examrush-db-config
- examrush-db-init

Kubernetes Secrets store sensitive configuration.

- examrush-app-secret
- examrush-db-secret

Sensitive values are not committed to the repository.
Secret templates are provided separately.

## 6. Persistent Storage

The PostgreSQL database uses a local Persistent Volume
on the database worker node.

| Property | Value |
|---|---|
| StorageClass | examrush-db-local |
| Capacity | 2 GiB |
| Access Mode | ReadWriteOnce |
| Reclaim Policy | Retain |
| Storage Path | /mnt/oes-postgres |
| Observed Status | Bound |

Database files remain on the worker node independently
of the lifecycle of the database pod.

The local volume is node-dependent and does not provide
automatic storage failover to another virtual machine.

## 7. Networking and Security

The application is accessible through a NodePort Service.

Application URL:

http://192.168.37.138:30080/portal/login

The database uses an internal ClusterIP Service
and is not directly exposed through a NodePort.

A NetworkPolicy is configured to restrict database
connections to authorized application workloads.

The application uses a restricted PostgreSQL runtime role
instead of the database administrator account.

The presence of the NetworkPolicy has been verified.
Final network isolation and security validation remain pending.

## 8. Deployment Procedure

The deployment uses the kubeadm overlay located at:

deploy/kubeadm/

Detailed database storage preparation and deployment
instructions are available in the existing deployment guide:

[Database Deployment Guide](../deploy/kubeadm/README.md)

The implementation followed these stages:

1. Prepare two Ubuntu virtual machines.
2. Install containerd and Kubernetes components.
3. Initialize the control plane using kubeadm.
4. Install Calico networking.
5. Join the database worker node.
6. Label nodes according to their workloads.
7. Prepare persistent storage on the database worker.
8. Create the project namespace and database Secret.
9. Deploy PostgreSQL and initialize the database.
10. Load synthetic testing records.
11. Back up the database and apply migration 003.
12. Build and import the application image.
13. Create the application Secret.
14. Deploy the application ConfigMap, Service and Deployment.
15. Verify application connectivity.
16. Scale the application to two replicas.
17. Verify automatic application pod recovery.

Application image build:

```bash
docker build -t examrush-app:k8s-v1 ./app
```

Import the image into the Kubernetes container runtime:

```bash
docker save examrush-app:k8s-v1 | sudo ctr -n k8s.io images import -
```

Validate the combined Kubernetes configuration:

```bash
kubectl kustomize deploy/kubeadm
```

## 9. Testing and Results

### 9.1 Cluster Readiness

Both Kubernetes nodes reached the Ready state.

The application and database workloads were scheduled
on their intended virtual machines.

Result: PASSED

### 9.2 Cross-node Database Connectivity

The application successfully communicated with PostgreSQL
across the two virtual machines.

The application endpoint returned HTTP 200 OK with:

- Application status: Running
- Database status: Connected
- Students: 1000
- Exams: 5
- Questions: 50

Result: PASSED

### 9.3 Database Persistence

Database record counts were checked before and after
database pod recreation during cluster recovery.

| Records | Before | After |
|---|---|---|
| Students | 1000 | 1000 |
| Instructors | 1 | 1 |
| Exams | 5 | 5 |
| Questions | 50 | 50 |

The Persistent Volume Claim remained Bound.

Result: PASSED for record-count persistence.

### 9.4 Database Migration

Migration 003 introduced the required_questions column
and its corresponding database permissions.

The migration completed successfully.

Existing record counts remained unchanged.

Result: PASSED

### 9.5 Horizontal Scaling

The application was scaled from one replica to two replicas.

```bash
kubectl scale deployment examrush-app -n examrush --replicas=2
```

| Metric | Before | After |
|---|---|---|
| Application Replicas | 1 | 2 |
| Available RAM on VM1 | 1.2 GiB | 1.1 GiB |

Both application replicas reached the Running state.

The final deployment configuration was updated to
maintain two replicas.

Result: PASSED

### 9.6 Application Self-healing

One application pod was intentionally deleted.

Deleted pod:

examrush-app-5dc75fdb6f-n485q

Automatically created replacement:

examrush-app-5dc75fdb6f-9d9zt

Kubernetes restored the deployment to two available replicas.

The application returned HTTP 200 OK after recovery,
with the database connection still working.

Result: PASSED

### 9.7 Final Stability Check

| Metric | Observed Result |
|---|---|
| Kubernetes Nodes | 2/2 Ready |
| Application Replicas | 2/2 Available |
| Database Replicas | 1/1 Ready |
| Current Project Pod Restarts | 0 |
| Persistent Volume Claim | Bound |
| Available RAM on VM1 | 1.1 GiB |
| HTTP Response | 200 OK |

Result: PASSED at the time of observation.

## 10. Limitations

- The deployment uses two resource-constrained virtual machines.
- Application scaling was limited to two replicas.
- Both application replicas run on the same virtual machine.
- The database has a single replica.
- The control plane is not highly available.
- Local storage depends on the database worker node.
- Pod recovery does not guarantee recovery from VM failure.
- Continuous availability during recovery was not measured.
- Database persistence was verified using record counts,
  not a complete record-by-record integrity comparison.
- The database backup was created but restore validation
  remains pending for this deployment.
- Local HTTP is used for demonstration purposes.
- Swap must remain disabled for the current cluster configuration.

## 11. Pending Validation

- [ ] Provision dedicated demonstration accounts.
- [ ] Verify instructor authentication and exam creation.
- [ ] Verify question creation and exam publishing.
- [ ] Verify student authentication and exam submission.
- [ ] Verify automatic grading and results.
- [ ] Verify the live AI assistant within Kubernetes.
- [ ] Complete shared-cluster network policy verification.
- [ ] Complete shared-cluster security validation.

## 12. Conclusion

The Kubernetes deployment successfully demonstrates
cross-node communication, horizontal application scaling,
automatic application pod recovery, and persistent database storage.

The infrastructure is operational, with two application
replicas and one PostgreSQL replica.

Final functional and security validation must be completed
before the deployment is considered fully validated.
