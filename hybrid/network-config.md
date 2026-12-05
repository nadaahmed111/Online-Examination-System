
# ExamRush Hybrid Deployment - Network Configuration

## 1. Overview

The ExamRush hybrid deployment combines a Kubernetes-hosted
Flask application with a native PostgreSQL database running
on a separate Ubuntu virtual machine.

The database runs outside Kubernetes to separate application
workloads from persistent database storage.

## 2. Network Architecture

| Component | Hostname | IP Address |
|-----------|----------|------------|
| Application-side VM | toumas-examrush | 192.168.17.128 |
| Database VM | examrush-database | 192.168.17.137 |

- Virtualization: VMware Workstation Pro
- Operating System: Ubuntu 26.04.1
- Network Subnet: 192.168.17.0/24
- Network Interface: ens33
- Database Port: TCP 5432
- Application Port: TCP 8080

## 3. Architecture Diagram

```text
Kubernetes Application (Planned)
        |
   Flask + Gunicorn
        |
   Application-side VM
    192.168.17.128
        |
        | TCP 5432 / TLS
        |
     UFW Firewall
        |
     Database VM
    192.168.17.137
        |
  Native PostgreSQL 18.6
        |
  Persistent Local Storage
```

## 4. PostgreSQL Network Configuration

Configuration file:

/etc/postgresql/18/main/postgresql.conf

```ini
listen_addresses = 'localhost,192.168.17.137'
port = 5432
max_connections = 100
```

PostgreSQL listens only on localhost and the database
VM network address.

## 5. Database Authentication

Configuration file:

/etc/postgresql/18/main/pg_hba.conf

```conf
hostssl examrush_db examrush_user 192.168.17.128/32 scram-sha-256
```

This rule authorizes encrypted database connections from
the application-side VM using SCRAM-SHA-256 authentication.

Database credentials must not be committed to GitHub.

The Kubernetes application will receive its database
password through a Kubernetes Secret.

## 6. Firewall Configuration

UFW is enabled on the database VM.

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.17.128 to any port 5432 proto tcp
sudo ufw enable
```

Verified firewall status:

```text
Status: active
Logging: on (low)
Default: deny (incoming), allow (outgoing)

To          Action      From
5432/tcp    ALLOW IN    192.168.17.128
```

The configured policy denies other unsolicited incoming
connections.

## 7. Database Configuration

| Setting | Value |
|---------|-------|
| PostgreSQL Version | 18.6 |
| Database Name | examrush_db |
| Database User | examrush_user |
| Database Host | 192.168.17.137 |
| Database Port | 5432 |
| Data Directory | /var/lib/postgresql/18/main |

## 8. Connectivity Testing

The following command was successfully executed from
the application-side VM:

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
| Server IP | 192.168.17.137 |
| Client IP | 192.168.17.128 |
| Student Records | 1000 |
| Exam Records | 5 |
| Question Records | 50 |
| Connection Encryption | TLS 1.3 |
| Remote Authentication | Passed |
| Post-Firewall Connectivity | Passed |

## 9. Security Measures

- Separate application and database environments.
- Restricted PostgreSQL listening addresses.
- Source-IP-based firewall rules.
- Default-deny incoming firewall policy.
- SCRAM-SHA-256 password authentication.
- Encrypted database connections using TLS.
- No hardcoded database passwords in deployment files.
- Planned Kubernetes Secret integration.

## 10. Pending Integration and Limitations

- Kubernetes pod-to-database connectivity must be tested.
- Actual Kubernetes source IP addresses must be confirmed.
- Firewall and PostgreSQL access rules may require updates
  based on the cluster networking configuration.
- VM IP addresses must remain stable.
- TLS certificate identity verification is not yet configured.
- Unauthorized-source firewall testing remains pending.
- Database persistence and recovery testing remain pending.

VM-to-VM connectivity has been verified successfully.
Full Kubernetes hybrid integration is pending.
