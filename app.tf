resource "azurerm_virtual_network" "app" {
  name                = "vnet-app"
  address_space       = ["10.1.0.0/16"]
  location            = "northeurope"
  resource_group_name = data.azurerm_resource_group.main.name
}

resource "azurerm_storage_account" "app" {
  name                     = "studentappdata"
  resource_group_name      = data.azurerm_resource_group.main.name
  location                 = var.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  tags                     = data.azurerm_resource_group.main.tags
}

resource "azurerm_nat_gateway" "app" {
  name                = "nat-app"
  location            = var.location
  resource_group_name = data.azurerm_resource_group.main.name
  tags                = data.azurerm_resource_group.main.tags
}
