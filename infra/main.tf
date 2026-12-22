# tylerbailey.com at Cloudflare: HTTPS, the oldest TLS version allowed, and the security headers.
# DNS and mail routing aren't managed here.

terraform {
  required_version = ">= 1.8"

  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.0"
    }
  }
}

# The token comes from CLOUDFLARE_API_TOKEN.
provider "cloudflare" {}

variable "zone_id" {
  description = "The tylerbailey.com zone at Cloudflare."
  type        = string
}

locals {
  # One file for the headers: Cloudflare sends them, and build.py --serve sends them in a local preview.
  headers = jsondecode(file("${path.module}/headers.json"))

  set = { for group, items in local.headers : group => {
    for name, value in items : name => { operation = "set", value = value }
  } }
}

resource "cloudflare_zone_setting" "tls" {
  for_each = {
    always_use_https = "on"
    min_tls_version  = "1.2"
  }

  zone_id    = var.zone_id
  setting_id = each.key
  value      = each.value
}

# Browsers remember for a year to use https only, on every name under the domain.
resource "cloudflare_zone_setting" "hsts" {
  zone_id    = var.zone_id
  setting_id = "security_header"

  value = {
    strict_transport_security = {
      enabled            = true
      max_age            = 31536000
      include_subdomains = true
      preload            = false
      nosniff            = true
    }
  }
}

resource "cloudflare_ruleset" "headers" {
  zone_id = var.zone_id
  name    = "Security headers"
  kind    = "zone"
  phase   = "http_response_headers_transform"

  rules = [
    {
      ref               = "headers_everywhere"
      description       = "Security headers on every response"
      expression        = "true"
      action            = "rewrite"
      action_parameters = { headers = local.set["everywhere"] }
    },
    {
      # Not on the PDF: a browser's PDF viewer needs what this policy blocks.
      ref               = "content_policy"
      description       = "Content policy on everything but downloads"
      expression        = "not starts_with(http.request.uri.path, \"/downloads/\")"
      action            = "rewrite"
      action_parameters = { headers = local.set["pages"] }
    },
  ]
}
