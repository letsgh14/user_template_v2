# Zasoby istnieją już w RG, ale nie ma ich w stanie, którego używa CD. Bloki import przejmują je
# przy `apply` zamiast tworzyć od nowa. Gdy zasób jest już w stanie, blok nic nie robi.
# Usuń ten plik przed `apply` w pustej RG: import nieistniejącego zasobu kończy się błędem.

import {
  to = azurerm_monitor_action_group.main
  id = "${data.azurerm_resource_group.main.id}/providers/Microsoft.Insights/actionGroups/ag-demo"
}

import {
  to = azurerm_monitor_activity_log_alert.deletes
  id = "${data.azurerm_resource_group.main.id}/providers/Microsoft.Insights/activityLogAlerts/alert-resource-delete"
}

import {
  to = azurerm_private_dns_zone.internal
  id = "${data.azurerm_resource_group.main.id}/providers/Microsoft.Network/privateDnsZones/demo.internal"
}
