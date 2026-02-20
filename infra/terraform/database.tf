# Managed PostgreSQL
resource "digitalocean_database_cluster" "postgres" {
  name       = "yield-${var.environment}-db"
  engine     = "pg"
  version    = "16"
  size       = var.db_size
  region     = var.region
  node_count = 1

  private_network_uuid = digitalocean_vpc.main.id

  tags = ["yield", var.environment, "database"]
}

# Database
resource "digitalocean_database_db" "app" {
  cluster_id = digitalocean_database_cluster.postgres.id
  name       = var.db_name
}

# Database user
resource "digitalocean_database_user" "app" {
  cluster_id = digitalocean_database_cluster.postgres.id
  name       = "yield_app"
}

# Database firewall - only allow droplet access
resource "digitalocean_database_firewall" "app" {
  cluster_id = digitalocean_database_cluster.postgres.id

  rule {
    type  = "droplet"
    value = digitalocean_droplet.app.id
  }
}
