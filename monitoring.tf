variable "alert_email" {
  description = "Adres odbiorcy alertów (demo)."
  type        = string
  default     = "gh14@letscodeai.eu"
}

resource "azurerm_monitor_action_group" "main" {
  name                = "ag-demo"
  resource_group_name = data.azurerm_resource_group.main.name
  short_name          = "demo"
  tags                = data.azurerm_resource_group.main.tags
  location            = "global"

  email_receiver {
    name          = "student"
    email_address = var.alert_email
  }
}

resource "azurerm_monitor_activity_log_alert" "deletes" {
  name                = "alert-resource-delete"
  description         = "Alert przy usunięciu grupy zasobów."
  resource_group_name = data.azurerm_resource_group.main.name
  location            = "global" # Alerty activity log są globalne (wyjątek od var.location).
  scopes              = [data.azurerm_resource_group.main.id]
  tags                = data.azurerm_resource_group.main.tags

  criteria {
    category       = "Administrative"
    operation_name = "Microsoft.Resources/subscriptions/resourceGroups/delete"
  }

  action {
    action_group_id = azurerm_monitor_action_group.main.id
  }
}
