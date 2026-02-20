# Spaces bucket for PDF storage
resource "digitalocean_spaces_bucket" "pdfs" {
  name   = var.spaces_bucket_name
  region = var.region
  acl    = "private"

  versioning {
    enabled = true
  }

  lifecycle_rule {
    id      = "expire-old-versions"
    enabled = true

    noncurrent_version_expiration {
      days = 30
    }
  }
}

# CORS configuration for Spaces (if needed for direct browser uploads)
resource "digitalocean_spaces_bucket_cors_configuration" "pdfs" {
  bucket = digitalocean_spaces_bucket.pdfs.id
  region = var.region

  cors_rule {
    allowed_headers = ["*"]
    allowed_methods = ["GET", "HEAD"]
    allowed_origins = ["https://${var.subdomain}.${var.domain}"]
    max_age_seconds = 3600
  }
}
