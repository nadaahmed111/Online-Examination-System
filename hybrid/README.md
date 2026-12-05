
# ExamRush Hybrid Deployment

## 1. Overview

The ExamRush Hybrid Deployment combines a containerized
Flask application running inside Kubernetes with a native
PostgreSQL database running on a separate Ubuntu VM.

This architecture separates application workloads from
persistent database storage and allows the application
and database to be managed independently.

## 2. Objectives

- Deploy the application using Kubernetes.
- Run PostgreSQL natively outside Kubernetes.
- Establish restricted and encrypted database connectivity.
- Separate application and database resources.
- Support independent application scaling.
- Preserve database records during application restarts.
- Document a reproducible deployment process.

## 3. Architecture

```text
                 Client
                    |
          Kubernetes Service
                    |
          +---------+---------+
          |                   |
      Flask Pod 1         Flask Pod 2
          |                   |
          +---------+---------+
                    |
              TCP Port 5432
              TLS Encryption
                    |
               UFW Firewall
                    |
          Native PostgreSQL 18
             192.168.17.137
                    |
           Persistent Storage
```

The Kubernetes portion represents the planned deployment.
Native PostgreSQL and VM-to-VM connectivity are verified.

## 4. Technologies

| Technology | Purpose |
|------------|---------|
| Ubuntu | Virtual machine operating system |
| VMware Workstation Pro | Virtualization |
| Kubernetes | Application orchestration |
| Docker | Application container image |
| Flask | Web application |
| Gunicorn | Application server |
| PostgreSQL 18.6 | Native database |
| Psycopg | Python database connectivity |
| UFW | Network access restriction |
| TLS | Database connection encryption |
| Git and GitHub | Version control |

## 5. Project Files

```text
hybrid/
├── app-deployment.yaml
├── database-setup.sh
├── network-config.md
└── README.md
```

- app-deployment.yaml: Kubernetes Deployment and Service.
- database-setup.sh: Native PostgreSQL provisioning script.
- network-config.md: Network and security documentation.
- README.md: Deployment instructions and testing procedures.

## 6. Database Environment

| Setting | Value |
|---------|-------|
| Database VM | examrush-database |
| Database IP | 192.168.17.137 |
| Application-side VM | toumas-examrush |
| Application-side IP | 192.168.17.128 |
| Database Name | examrush_db |
| Database User | examrush_user |
| Database Port | 5432 |
| Application Port | 8080 |
| PostgreSQL Version | 18.6 |

## 7. Native Database Setup

The database was installed and configured manually
on a dedicated Ubuntu VM.

For provisioning a fresh database VM, copy or clone
the ExamRush repository onto that VM and run:

```bash
cd ExamRush
chmod +x hybrid/database-setup.sh
./hybrid/database-setup.sh
```

The script installs PostgreSQL, creates the database
and user, imports the schema and seed data, and
configures restricted network access.

The script requires interactive password entry.

The script has passed Bash syntax validation but has
not yet been execution-tested.

Do not rerun it against an existing initialized database
without reviewing the script and backing up the data.

Review firewall rules before enabling UFW:

```bash
sudo ufw show added
sudo ufw enable
sudo ufw status verbose
```

Use the VM console to avoid accidental SSH lockouts.

## 8. Application Image

Build the application image on a machine with Docker:

```bash
docker build -t examrush-app:latest ./app
```

The image must be available to the Kubernetes cluster
through a container registry or a cluster-specific
image-loading mechanism.

The final image name and loading method must be
confirmed with the Kubernetes team.

## 9. Kubernetes Secret

Create the database password Secret in the same
namespace as the application deployment.

Run the following commands in Bash:

```bash
read -rsp "Database password: " DB_PASSWORD
echo

printf '%s' "$DB_PASSWORD" | \
kubectl create secret generic examrush-hybrid-secret \
  --from-file=DB_PASSWORD=/dev/stdin

unset DB_PASSWORD
```

Never commit actual database passwords to GitHub.

Kubernetes Secrets require appropriate access controls
and encryption at rest for production environments.

## 10. Deploy the Hybrid Application

Before deployment:

- Confirm the Kubernetes cluster is operational.
- Confirm the correct Kubernetes context and namespace.
- Make the application image available to the cluster.
- Confirm the database IP is reachable from the pods.
- Confirm the actual source IP of database connections.
- Update PostgreSQL and firewall rules if necessary.

Validate the deployment:

```bash
kubectl apply --dry-run=server -f hybrid/app-deployment.yaml
```

Deploy the application:

```bash
kubectl apply -f hybrid/app-deployment.yaml
```

Check the deployment:

```bash
kubectl get deployments
kubectl get pods -o wide
kubectl get services
```

Check rollout status:

```bash
kubectl rollout status deployment/examrush-hybrid-app
```

## 11. Application Testing

Forward the Kubernetes Service to the local machine:

```bash
kubectl port-forward svc/examrush-hybrid-service 8080:8080
```

Open another terminal and run:

```bash
curl http://localhost:8080/
```

Expected response for the initial seeded dataset:

```json
{
  "application": "ExamRush",
  "status": "Running",
  "database": "Connected",
  "students": 1000,
  "exams": 5,
  "questions": 50
}
```

This is the expected response, not a completed
Kubernetes integration test result.

## 12. Database Connectivity Testing

The following command was successfully executed
from the application-side VM:

```bash
psql "host=192.168.17.137 port=5432 dbname=examrush_db user=examrush_user sslmode=require" -W
```

Verification queries:

```sql
SELECT inet_server_addr(), inet_client_addr();
SELECT COUNT(*) FROM students;
SELECT COUNT(*) FROM exams;
SELECT COUNT(*) FROM questions;
```

Verified results:

| Test | Result |
|------|--------|
| Database Server IP | 192.168.17.137 |
| Client IP | 192.168.17.128 |
| Students | 1000 |
| Exams | 5 |
| Questions | 50 |
| TLS Encryption | TLS 1.3 |
| Remote Authentication | Passed |
| Post-Firewall Connectivity | Passed |

## 13. Application Scaling Test

After successful Kubernetes integration, scale
the application to three replicas:

```bash
kubectl scale deployment examrush-hybrid-app --replicas=3
kubectl rollout status deployment/examrush-hybrid-app
kubectl get pods -o wide
```

Verify the application endpoint remains accessible.

Restore the original replica count:

```bash
kubectl scale deployment examrush-hybrid-app --replicas=2
```

Status: Pending.

## 14. Persistence and Recovery Testing

After successful Kubernetes integration, record
the database contents and restart the application:

```bash
kubectl rollout restart deployment/examrush-hybrid-app
kubectl rollout status deployment/examrush-hybrid-app
```

Verify that the application reconnects to PostgreSQL
and that the existing database records remain available.

A separate controlled database restart test should
also verify that stored records survive a PostgreSQL
service restart.

Status: Pending.

## 15. Security Measures

- Native PostgreSQL isolated on a separate VM.
- Restricted PostgreSQL listening addresses.
- Source-IP-based firewall restrictions.
- Default-deny incoming firewall policy.
- SCRAM-SHA-256 password authentication.
- TLS-encrypted database connections.
- Kubernetes Secret for database credentials.
- No database password stored in GitHub.
- Kubernetes readiness and liveness probes.
- Application CPU and memory limits.

TLS encryption is enabled, but server certificate
identity verification is not yet configured.

## 16. Benefits and Limitations

### Benefits

- Independent application and database management.
- Application scaling without relocating database data.
- Separation of compute and persistent storage.
- Reduced coupling between application and database.
- Restricted database network access.

### Limitations

- External database network connectivity is required.
- VM IP addresses must remain stable.
- The database VM is a single point of failure.
- Database backups and recovery procedures are required.
- Kubernetes source IPs must be confirmed.
- TLS certificate identity verification remains pending.

## 17. Implementation Status

| Task | Status |
|------|--------|
| Separate database VM | Completed |
| Native PostgreSQL installation | Completed |
| Database schema and seed data | Completed |
| Restricted database authentication | Completed |
| Firewall configuration | Completed |
| VM-to-VM connectivity | Passed |
| Post-firewall connectivity | Passed |
| Database setup script | Syntax validated |
| Network documentation | Prepared |
| Kubernetes manifest | Prepared |
| Kubernetes manifest server validation | Pending |
| Pod-to-database connectivity | Pending |
| Application scaling test | Pending |
| Persistence and recovery test | Pending |
| Unauthorized-source firewall test | Pending |

## 18. Conclusion

The native PostgreSQL environment has been successfully
configured and verified on a separate Ubuntu VM.

Encrypted remote database connectivity and restricted
firewall configuration have been verified.

The Kubernetes application deployment has been prepared.
Full hybrid integration and application-level testing
remain pending until the Kubernetes environment and
container image are available.
