# DigitalOcean credentials
variable "do_token" {
  description = "DigitalOcean API token"
  type        = string
  sensitive   = true
}

variable "spaces_access_key_id" {
  description = "DigitalOcean Spaces access key"
  type        = string
  sensitive   = true
}

variable "spaces_secret_access_key" {
  description = "DigitalOcean Spaces secret key"
  type        = string
  sensitive   = true
}

# Cloudflare credentials
variable "cloudflare_api_token" {
  description = "Cloudflare API token"
  type        = string
  sensitive   = true
}

variable "cloudflare_zone_id" {
  description = "Cloudflare zone ID for the domain"
  type        = string
}

# Infrastructure settings
variable "region" {
  description = "DigitalOcean region"
  type        = string
  default     = "nyc3"
}

variable "droplet_size" {
  description = "Droplet size slug"
  type        = string
  default     = "s-2vcpu-4gb" # $24/mo - can bump to s-4vcpu-8gb if needed
}

variable "ssh_public_key" {
  description = "SSH public key for droplet access"
  type        = string
}

variable "ssh_key_name" {
  description = "Name for the SSH key in DigitalOcean"
  type        = string
  default     = "yield-innovations-deploy"
}

# Application settings
variable "domain" {
  description = "Domain name (e.g., yieldinnovations.com)"
  type        = string
}

variable "subdomain" {
  description = "Subdomain for the app (e.g., app)"
  type        = string
  default     = "app"
}

variable "environment" {
  description = "Environment name (prod)"
  type        = string
  default     = "prod"
}

# Database settings
variable "db_size" {
  description = "Managed Postgres size slug"
  type        = string
  default     = "db-s-1vcpu-1gb" # $15/mo
}

variable "db_name" {
  description = "Database name"
  type        = string
  default     = "yield_innovations"
}

# Spaces bucket
variable "spaces_bucket_name" {
  description = "Name for the Spaces bucket (PDFs)"
  type        = string
  default     = "yield-innovations-pdfs"
}
