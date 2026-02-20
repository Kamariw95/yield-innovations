output "droplet_ip" {
  description = "Droplet public IP (use this for SSH and GitHub secrets)"
  value       = digitalocean_droplet.app.ipv4_address
}

output "droplet_ip_private" {
  description = "Droplet private IP (for VPC-internal communication)"
  value       = digitalocean_droplet.app.ipv4_address_private
}

output "database_host" {
  description = "Database private hostname"
  value       = digitalocean_database_cluster.postgres.private_host
}

output "database_port" {
  description = "Database port"
  value       = digitalocean_database_cluster.postgres.port
}

output "database_name" {
  description = "Database name"
  value       = digitalocean_database_db.app.name
}

output "database_user" {
  description = "Database username"
  value       = digitalocean_database_user.app.name
}

output "database_password" {
  description = "Database password"
  value       = digitalocean_database_user.app.password
  sensitive   = true
}

output "database_uri" {
  description = "Full database connection URI"
  value       = "postgresql://${digitalocean_database_user.app.name}:${digitalocean_database_user.app.password}@${digitalocean_database_cluster.postgres.private_host}:${digitalocean_database_cluster.postgres.port}/${digitalocean_database_db.app.name}?sslmode=require"
  sensitive   = true
}

output "spaces_bucket" {
  description = "Spaces bucket name"
  value       = digitalocean_spaces_bucket.pdfs.name
}

output "spaces_endpoint" {
  description = "Spaces endpoint URL"
  value       = "https://${var.region}.digitaloceanspaces.com"
}

output "app_url" {
  description = "Application URL"
  value       = "https://${var.subdomain}.${var.domain}"
}
