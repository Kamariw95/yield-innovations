# Cloudflare DNS record pointing directly to droplet IP
# Proxied mode means Cloudflare handles SSL and hides the origin IP
# If droplet is recreated, this record updates automatically
resource "cloudflare_record" "app" {
  zone_id = var.cloudflare_zone_id
  name    = var.subdomain
  content = digitalocean_droplet.app.ipv4_address
  type    = "A"
  ttl     = 1 # Auto (proxied)
  proxied = true
}
