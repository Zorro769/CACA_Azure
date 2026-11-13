
terraform {
  required_providers {
    render = {
      source  = "render-oss/render"
      version = "~> 1.9"
    }
  }
}

variable "render_api_key" {
  type      = string
  sensitive = true
}

variable "render_owner_id" {
  type = string
}

variable "database_url" {
  type      = string
  sensitive = true
}

provider "render" {
  api_key  = var.render_api_key
  owner_id = var.render_owner_id
}

# 4. PostgreSQL Database
resource "render_postgres" "recipes_db" {
  name    = "wsbrecipes-pgdb"
  plan    = "free"
  region  = "oregon"
  version = "18"
}

# 5. Web Service - Docker Image from GHCR
resource "render_web_service" "recipes_app" {
  name   = "recipes-app"
  plan   = "free"
  region = "oregon"

  runtime_source = {
    image = {
      image_url = "ghcr.io/meritorewak/caca_azure"
      tag       = "latest"
    }
  }

  env_vars = {
    DATABASE_URL = {
      value = replace(
        var.database_url,
        "^postgresql://",
        "postgresql+psycopg2://"
      )
    }

    PORT = {
      value = "5000"
    }
  }
}
