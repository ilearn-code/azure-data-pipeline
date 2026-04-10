# Step 3: Import Existing Resources into Terraform

**Duration**: ~20-30 minutes  
**Goal**: Import resources created in Step 1 into Terraform state

## Overview

Resources created manually in Azure Portal exist only in Azure. Terraform doesn't know about them yet. We use `terraform import` to tell Terraform about existing resources and bring them under management.

### Why Import?

- ✅ Manage existing infrastructure with Terraform
- ✅ Add automation to manual resources
- ✅ Maintain single source of truth (Terraform code + state)
- ✅ Prepare for CI/CD automation

---

## Prerequisites

✅ Completed Step 1 (resources created in Portal)  
✅ Terraform files from Step 2 created  
✅ Azure CLI authenticated (`az login`)  
✅ In terminal: `cd terraform/environments/dev`

---

## How Terraform Import Works

**Command Structure**:
```bash
terraform import <resource_type>.<local_name> <azure_resource_id>
```

**Example**:
```bash
terraform import azurerm_resource_group.main /subscriptions/12345/resourceGroups/rg-data-pipelines-dev
```

---

## Step 1: Find Resource IDs

Before importing, you need the Azure Resource IDs. You can find them:

### Option A: Azure Portal
1. Go to resource
2. Click **JSON View** or look for "Resource ID" field
3. Copy the full ID

### Option B: Azure CLI
```bash
# List all resources in your subscription
az resource list --query "[].id" -o table

# Or specific resource:
az resource show --resource-group rg-data-pipelines-dev --name adf-data-pipelines-dev --resource-type Microsoft.DataFactory/factories --query id
```

---

## Step 2: Update terraform.tfvars

Before importing, update `terraform/environments/dev/terraform.tfvars` with your actual resource names:

```hcl
# Use the EXACT names from Step 1
resource_group_name        = "rg-data-pipelines-dev"
storage_account_name       = "stdtpdev12345"      # Your actual storage account name
key_vault_name             = "kv-data-pipelines-abc123"  # Your actual key vault name
data_factory_name          = "adf-data-pipelines-dev"
```

---

## Step 3: Initialize Terraform

```bash
cd terraform/environments/dev
terraform init
```

This loads providers and initializes the working directory.

---

## Step 4: Import Resources

### 4a: Import Resource Group

```bash
terraform import azurerm_resource_group.main /subscriptions/{SUBSCRIPTION_ID}/resourceGroups/rg-data-pipelines-dev
```

Replace `{SUBSCRIPTION_ID}` with your subscription ID:
```bash
# Get your subscription ID:
az account show --query id -o tsv

# Then import (example):
terraform import azurerm_resource_group.main /subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-data-pipelines-dev
```

**Expected Output**:
```
azurerm_resource_group.main: Importing from ID "/subscriptions/.../resourceGroups/rg-data-pipelines-dev"...
azurerm_resource_group.main: Import successful!
```

### 4b: Import Storage Account

```bash
# First, find the storage account resource ID:
az storage account show --resource-group rg-data-pipelines-dev --name stdtpdev12345 --query id

# Then import:
terraform import azurerm_storage_account.storage /subscriptions/{SUBSCRIPTION_ID}/resourceGroups/rg-data-pipelines-dev/providers/Microsoft.Storage/storageAccounts/stdtpdev12345
```

### 4c: Import Storage Containers

```bash
# Import each container individually:
terraform import azurerm_storage_container.containers["source-data"] /subscriptions/{SUBSCRIPTION_ID}/resourceGroups/rg-data-pipelines-dev/providers/Microsoft.Storage/storageAccounts/stdtpdev12345/blobServices/default/containers/source-data

terraform import azurerm_storage_container.containers["processed-data"] /subscriptions/{SUBSCRIPTION_ID}/resourceGroups/rg-data-pipelines-dev/providers/Microsoft.Storage/storageAccounts/stdtpdev12345/blobServices/default/containers/processed-data
```

### 4d: Import Key Vault

```bash
az keyvault show --name kv-data-pipelines-abc123 --query id

terraform import azurerm_key_vault.keyvault /subscriptions/{SUBSCRIPTION_ID}/resourceGroups/rg-data-pipelines-dev/providers/Microsoft.KeyVault/vaults/kv-data-pipelines-abc123
```

### 4e: Import Key Vault Secrets

```bash
# For each secret:
terraform import azurerm_key_vault_secret.secrets["StorageAccountKey"] /subscriptions/{SUBSCRIPTION_ID}/resourceGroups/rg-data-pipelines-dev/providers/Microsoft.KeyVault/vaults/kv-data-pipelines-abc123/secrets/StorageAccountKey/version

# Get the version if needed:
az keyvault secret show --vault-name kv-data-pipelines-abc123 --name StorageAccountKey --query id
```

### 4f: Import Data Factory

```bash
az data-factory show --resource-group rg-data-pipelines-dev --factory-name adf-data-pipelines-dev --query id

terraform import azurerm_data_factory.adf /subscriptions/{SUBSCRIPTION_ID}/resourceGroups/rg-data-pipelines-dev/providers/Microsoft.DataFactory/factories/adf-data-pipelines-dev
```

---

## Step 5: Verify Imports

After importing all resources, verify the state:

```bash
# List all resources in Terraform state:
terraform state list

# Show details of a specific resource:
terraform state show azurerm_resource_group.main

# Show the full state (detailed):
terraform state show
```

Expected output:
```
azurerm_resource_group.main
azurerm_storage_account.storage
azurerm_storage_container.containers["processed-data"]
azurerm_storage_container.containers["source-data"]
azurerm_key_vault.keyvault
azurerm_key_vault_secret.secrets["StorageAccountKey"]
azurerm_key_vault_secret.secrets["StorageAccountName"]
azurerm_data_factory.adf
```

---

## Step 6: Plan and Validate

```bash
# Check if Terraform configuration matches imported resources:
terraform plan
```

### Expected Output:
```
No changes. Your infrastructure matches the configuration.
```

If there are differences, update `terraform.tfvars` or Terraform code to match the actual resources.

---

## Troubleshooting

### Issue: "Resource not found"
**Solution**: Double-check the resource ID and name

```bash
# List resources to verify names:
az resource list --resource-group rg-data-pipelines-dev --query "[].name"
```

### Issue: "Resource already managed by Terraform"
**Solution**: This means it's already imported. Check the state:

```bash
terraform state show <resource_name>
```

### Issue: "Invalid access policy" after importing Key Vault
**Solution**: Key Vault access policies may differ. Update the module or import them separately.

---

## Quick Reference: All Import Commands

```bash
#!/bin/bash
# Replace YOUR_SUBSCRIPTION_ID and resource names

SUBSCRIPTION_ID="YOUR_SUBSCRIPTION_ID"
RG_NAME="rg-data-pipelines-dev"
STORAGE_NAME="stdtpdev12345"
KEYVAULT_NAME="kv-data-pipelines-abc123"
ADF_NAME="adf-data-pipelines-dev"

# Resource Group
terraform import azurerm_resource_group.main /subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RG_NAME

# Storage Account
terraform import azurerm_storage_account.storage /subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RG_NAME/providers/Microsoft.Storage/storageAccounts/$STORAGE_NAME

# Storage Containers
terraform import "azurerm_storage_container.containers[\"source-data\"]" /subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RG_NAME/providers/Microsoft.Storage/storageAccounts/$STORAGE_NAME/blobServices/default/containers/source-data
terraform import "azurerm_storage_container.containers[\"processed-data\"]" /subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RG_NAME/providers/Microsoft.Storage/storageAccounts/$STORAGE_NAME/blobServices/default/containers/processed-data

# Key Vault
terraform import azurerm_key_vault.keyvault /subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RG_NAME/providers/Microsoft.KeyVault/vaults/$KEYVAULT_NAME

# Data Factory
terraform import azurerm_data_factory.adf /subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RG_NAME/providers/Microsoft.DataFactory/factories/$ADF_NAME
```

Save this as `scripts/import-resources.sh` and run:
```bash
chmod +x scripts/import-resources.sh
./scripts/import-resources.sh
```

---

## What Happens Next?

After importing:
1. ✅ Terraform state file matches your Azure resources
2. ✅ You can now modify resources with Terraform
3. ✅ Future changes can be automized with CI/CD
4. ✅ All infrastructure is version-controlled (code)

---

## Key Takeaways

- **Import brings existing resources under Terraform management**
- **Resource IDs are unique identifiers in Azure**
- **Always verify with `terraform plan`**
- **State file is critical—protect it!**

---

## Next Steps

➡️ Go to [Step 4: Key Vault Integration](Step4-KeyVault-Integration.md)

---
