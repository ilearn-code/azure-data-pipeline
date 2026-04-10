#!/bin/bash
# Helper script to import Azure resources into Terraform state
# This script can be customized with your actual resource IDs

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
SUBSCRIPTION_ID=$(az account show --query id -o tsv)
RESOURCE_GROUP="rg-data-pipelines-dev"

echo "========================================="
echo "Terraform Import Helper Script"
echo "========================================="
echo ""
echo "Subscription ID: $SUBSCRIPTION_ID"
echo "Resource Group: $RESOURCE_GROUP"
echo ""

# Change to terraform working directory
cd terraform/environments/dev || exit 1

# Initialize Terraform
echo "Initializing Terraform..."
terraform init

echo ""
echo "========================================="
echo "Starting Resource Imports"
echo "========================================="
echo ""

# Function to import a resource
import_resource() {
    local resource_type=$1
    local resource_name=$2
    local resource_id=$3
    
    echo -e "${YELLOW}Importing: $resource_name${NC}"
    echo "Resource Type: $resource_type"
    echo "Resource ID: $resource_id"
    echo ""
    
    if terraform import "$resource_type.$resource_name" "$resource_id"; then
        echo -e "${GREEN}✓ Successfully imported $resource_name${NC}"
    else
        echo -e "${RED}❌ Failed to import $resource_name${NC}"
        echo "Please check the resource ID and try again manually."
    fi
    echo ""
}

# 1. Import Resource Group
echo -e "${YELLOW}Step 1: Importing Resource Group...${NC}"
RG_ID="/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP"
import_resource "azurerm_resource_group" "main" "$RG_ID"

# 2. Import Storage Account
echo -e "${YELLOW}Step 2: Importing Storage Account...${NC}"
echo "First, let me find your storage account..."
STORAGE_ACCOUNTS=$(az storage account list --resource-group $RESOURCE_GROUP --query "[].name" -o tsv)

if [ -z "$STORAGE_ACCOUNTS" ]; then
    echo -e "${RED}No storage accounts found. Skipping storage import.${NC}"
else
    for STORAGE_NAME in $STORAGE_ACCOUNTS; do
        echo "Found storage account: $STORAGE_NAME"
        STORAGE_ID="/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.Storage/storageAccounts/$STORAGE_NAME"
        import_resource "azurerm_storage_account" "storage" "$STORAGE_ID"
    done
fi

# 3. Import Storage Containers
echo -e "${YELLOW}Step 3: Importing Storage Containers...${NC}"
if [ ! -z "$STORAGE_NAME" ]; then
    CONTAINERS=$(az storage container list --account-name $STORAGE_NAME --query "[].name" -o tsv)
    
    if [ ! -z "$CONTAINERS" ]; then
        for CONTAINER in $CONTAINERS; do
            CONTAINER_ID="/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.Storage/storageAccounts/$STORAGE_NAME/blobServices/default/containers/$CONTAINER"
            # For containers with special names, the Terraform reference uses array notation
            import_resource "azurerm_storage_container.containers[\"$CONTAINER\"]" "containers[$CONTAINER]" "$CONTAINER_ID"
        done
    fi
fi

# 4. Import Key Vault
echo -e "${YELLOW}Step 4: Importing Key Vault...${NC}"
KEY_VAULTS=$(az keyvault list --resource-group $RESOURCE_GROUP --query "[].name" -o tsv)

if [ -z "$KEY_VAULTS" ]; then
    echo -e "${RED}No Key Vaults found. Skipping Key Vault import.${NC}"
else
    for KV_NAME in $KEY_VAULTS; do
        echo "Found Key Vault: $KV_NAME"
        KV_ID="/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.KeyVault/vaults/$KV_NAME"
        import_resource "azurerm_key_vault" "keyvault" "$KV_ID"
    done
fi

# 5. Import Key Vault Secrets
echo -e "${YELLOW}Step 5: Importing Key Vault Secrets...${NC}"
if [ ! -z "$KV_NAME" ]; then
    SECRETS=$(az keyvault secret list --vault-name $KV_NAME --query "[].name" -o tsv)
    
    if [ ! -z "$SECRETS" ]; then
        for SECRET in $SECRETS; do
            SECRET_URL=$(az keyvault secret show --vault-name $KV_NAME --name $SECRET --query id -o tsv)
            import_resource "azurerm_key_vault_secret.secrets[\"$SECRET\"]" "secrets[$SECRET]" "$SECRET_URL"
        done
    fi
fi

# 6. Import Data Factory
echo -e "${YELLOW}Step 6: Importing Data Factory...${NC}"
DATA_FACTORIES=$(az data-factory list --resource-group $RESOURCE_GROUP --query "[].name" -o tsv)

if [ -z "$DATA_FACTORIES" ]; then
    echo -e "${RED}No Data Factories found. Skipping Data Factory import.${NC}"
else
    for ADF_NAME in $DATA_FACTORIES; do
        echo "Found Data Factory: $ADF_NAME"
        ADF_ID="/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.DataFactory/factories/$ADF_NAME"
        import_resource "azurerm_data_factory" "adf" "$ADF_ID"
    done
fi

echo ""
echo "========================================="
echo "Import Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Review the imported resources:"
echo "   terraform state list"
echo ""
echo "2. Compare with your configuration:"
echo "   terraform plan"
echo ""
echo "3. If there are differences, update variables.tf or terraform.tfvars"
echo ""
echo "For more details, see docs/Step3-Terraform-Import.md"

cd - > /dev/null
