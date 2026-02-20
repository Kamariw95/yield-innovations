# SSH Key
resource "digitalocean_ssh_key" "deploy" {
  name       = var.ssh_key_name
  public_key = var.ssh_public_key
}

# VPC
resource "digitalocean_vpc" "main" {
  name   = "yield-${var.environment}-vpc"
  region = var.region
}

# Production Droplet
resource "digitalocean_droplet" "app" {
  name     = "yield-${var.environment}"
  size     = var.droplet_size
  image    = "docker-20-04"
  region   = var.region
  vpc_uuid = digitalocean_vpc.main.id
  ssh_keys = [digitalocean_ssh_key.deploy.fingerprint]

  tags = ["yield", var.environment, "app"]

  user_data = templatefile("${path.module}/user_data.sh", {
    environment = var.environment
  })
}

# No floating IP - Cloudflare DNS points directly to droplet IP
# When droplet is recreated, Terraform updates the DNS record automatically
# This avoids the DO floating IP URN inconsistency issue entirely

# Firewall
resource "digitalocean_firewall" "app" {
  name        = "yield-${var.environment}-fw"
  droplet_ids = [digitalocean_droplet.app.id]

  # SSH
  inbound_rule {
    protocol         = "tcp"
    port_range       = "22"
    source_addresses = ["0.0.0.0/0", "::/0"]
  }

  # HTTP (Cloudflare proxies to this)
  inbound_rule {
    protocol         = "tcp"
    port_range       = "80"
    source_addresses = ["0.0.0.0/0", "::/0"]
  }

  # All outbound TCP
  outbound_rule {
    protocol              = "tcp"
    port_range            = "1-65535"
    destination_addresses = ["0.0.0.0/0", "::/0"]
  }

  # All outbound UDP
  outbound_rule {
    protocol              = "udp"
    port_range            = "1-65535"
    destination_addresses = ["0.0.0.0/0", "::/0"]
  }

  # ICMP (ping)
  outbound_rule {
    protocol              = "icmp"
    destination_addresses = ["0.0.0.0/0", "::/0"]
  }
}

# Project (to group resources in DO console)
resource "digitalocean_project" "app" {
  name        = "Yield Innovations"
  description = "AI-powered product recommendation engine"
  purpose     = "Web Application"
  environment = var.environment == "prod" ? "Production" : "Development"

  resources = [
    digitalocean_droplet.app.urn,
    digitalocean_database_cluster.postgres.urn,
    digitalocean_spaces_bucket.pdfs.urn,
  ]
}
