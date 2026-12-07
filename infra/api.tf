# The environment and the container app are created with Azure CLI (--environment-mode WorkloadProfiles)
# and imported into terraform. Created by terraform, the environment ended up as an "express" environment,
# which can't pull images from ACR.
resource "azurerm_container_app_environment" "env" {
  name                = "${var.project_name}-cae"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location

  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }
}

# Identity the container app uses to pull images from ACR
resource "azurerm_user_assigned_identity" "api_pull" {
  name                = "${var.project_name}-api-acr-pull"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
}

resource "azurerm_role_assignment" "api_acr_pull" {
  scope                = azurerm_container_registry.acr.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.api_pull.principal_id
}

resource "azurerm_container_app" "api" {
  name                         = "${var.project_name}-api"
  resource_group_name          = azurerm_resource_group.rg.name
  container_app_environment_id = azurerm_container_app_environment.env.id
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.api_pull.id]
  }

  # pulls from ACR with the identity, no admin password needed
  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = azurerm_user_assigned_identity.api_pull.id
  }

  template {
    min_replicas = 0
    max_replicas = 1 # Nominatim rate limit is in memory, one replica keeps it at 1 req/s in total

    container {
      name   = "${var.project_name}-api" # same name as Azure CLI gave it
      image  = "acrdemou4jy4w.azurecr.io/backend:latest" # CD sets the real image, see lifecycle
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

  depends_on = [azurerm_role_assignment.api_acr_pull] # the role must exist before the first pull
}