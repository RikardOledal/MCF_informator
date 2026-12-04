resource "azurerm_container_app_environment" "env" {
  name                = "${var.project_name}-cae"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
}

resource "azurerm_container_app" "api" {
  name                         = "${var.project_name}-api"
  resource_group_name          = azurerm_resource_group.rg.name
  container_app_environment_id = azurerm_container_app_environment.env.id
  revision_mode                = "Single"

  # ACR admin password is created by terraform, so it can be managed here.
  # API keys (NVIDIA, Cohere, Logfire) are added manually in the portal, see lifecycle below.
  secret {
    name  = "acr-password"
    value = azurerm_container_registry.acr.admin_password
  }

  registry {
    server               = azurerm_container_registry.acr.login_server
    username             = azurerm_container_registry.acr.admin_username
    password_secret_name = "acr-password"
  }

  template {
    min_replicas = 0
    max_replicas = 1 # Nominatim rate limit is in memory, one replica keeps it at 1 req/s in total

    container {
      name   = "api"
      image  = "mcr.microsoft.com/k8se/quickstart:latest" # placeholder, CD sets the real image
      cpu    = 1.0
      memory = "2Gi"
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8000
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  lifecycle {
    ignore_changes = [
      secret,                         # API keys are added manually in the portal
      template[0].container[0].env,   # env vars are added manually in the portal
      template[0].container[0].image, # CD owns the image
    ]
  }
}