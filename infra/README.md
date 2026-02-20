# Infrastructure

Terraform and deployment configuration for Yield Innovations.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    PROD DROPLET (s-2vcpu-4gb)                   │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │    Nginx     │  │   FastAPI    │  │    Redis     │          │
│  │   (proxy)    │──│  + Celery    │──│  (container) │          │
│  │   :80        │  │   :8000      │  │   :6379      │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
         │
         │ Cloudflare (SSL termination)
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MANAGED SERVICES                            │
│                                                                  │
│  ┌──────────────────────────┐  ┌──────────────────────────┐    │
│  │     Managed Postgres     │  │      Spaces Bucket       │    │
│  │   (db-s-1vcpu-1gb)       │  │   (PDF storage)          │    │
│  └──────────────────────────┘  └──────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

## Prerequisites

1. **DigitalOcean Account** with API token
2. **Cloudflare Account** with domain configured
3. **GitHub Repository** with Actions enabled
4. **Spaces Bucket** for Terraform state (create manually first)

## Setup

### 1. Create Terraform State Bucket

Manually create a Spaces bucket for Terraform state:
- Name: `yield-terraform-state` (or your choice)
- Region: `nyc3`
- This stores your infrastructure state

### 2. Configure GitHub Secrets

Go to Settings → Secrets and variables → Actions → Secrets:

| Secret | Description |
|--------|-------------|
| `DO_TOKEN` | DigitalOcean API token |
| `SPACES_ACCESS_KEY_ID` | Spaces access key |
| `SPACES_SECRET_ACCESS_KEY` | Spaces secret key |
| `CF_API_TOKEN` | Cloudflare API token (Zone:Edit, DNS:Edit) |
| `CF_ZONE_ID` | Cloudflare zone ID for the domain |
| `SSH_PUBLIC_KEY` | SSH public key for droplet access |
| `SSH_PRIVATE_KEY` | SSH private key (for deployments) |

### 3. Configure GitHub Variables

Go to Settings → Secrets and variables → Actions → Variables:

| Variable | Example |
|----------|---------|
| `TERRAFORM_STATE_BUCKET` | `yield-terraform-state` |
| `DOMAIN` | `yieldinnovations.com` |
| `SUBDOMAIN` | `app` |

### 4. Run Terraform

1. Go to Actions → Terraform → Run workflow
2. Select `plan` to preview changes
3. Select `apply` to create infrastructure

### 5. Configure Deployment Secrets

After Terraform creates resources, add these secrets:

| Secret | Source |
|--------|--------|
| `DROPLET_IP` | Terraform output: `droplet_ip` |
| `DATABASE_URL` | Terraform output: `database_uri` |
| `SPACES_ENDPOINT` | `https://nyc3.digitaloceanspaces.com` |
| `SPACES_BUCKET` | Terraform output: `spaces_bucket` |
| `JWT_SECRET` | Generate: `openssl rand -hex 32` |
| `ANTHROPIC_API_KEY` | From Anthropic console |

### 6. Deploy Application

Push to `main` branch or run the Deploy workflow manually.

## Estimated Costs

| Resource | Size | Monthly Cost |
|----------|------|--------------|
| Droplet | s-2vcpu-4gb | ~$24 |
| Managed Postgres | db-s-1vcpu-1gb | ~$15 |
| Spaces | 250GB included | ~$5 |
| **Total** | | **~$44/mo** |

## Files

```
infra/
├── terraform/
│   ├── provider.tf      # DO + Cloudflare providers, S3 backend
│   ├── main.tf          # Droplet, VPC, firewall, floating IP
│   ├── database.tf      # Managed Postgres
│   ├── storage.tf       # Spaces bucket for PDFs
│   ├── dns.tf           # Cloudflare DNS record
│   ├── variables.tf     # Input variables
│   ├── outputs.tf       # Output values
│   └── user_data.sh     # Droplet bootstrap script
├── scripts/
│   └── setup-ssl.sh     # Manual SSL setup (if not using Cloudflare)
└── README.md
```

## Troubleshooting

### Why No Floating IP?

We intentionally don't use a floating/reserved IP because:
1. DigitalOcean has a known issue where the URN type changes between `do:floatingip` and `do:reservedip`
2. This causes Terraform to try to update the project resources, which fails
3. Since Cloudflare is proxied, the origin IP isn't exposed anyway
4. When the droplet is recreated, Terraform updates the DNS record automatically

### SSH Access

```bash
ssh root@$(terraform output -raw droplet_ip)
```

### View Logs

```bash
DROPLET_IP=$(terraform -chdir=infra/terraform output -raw droplet_ip)
ssh root@$DROPLET_IP "docker compose -f /opt/yield-innovations/docker-compose.prod.yml logs -f"
```

### Force Redeploy

Run the Deploy workflow manually from the Actions tab.
