# Step 4: Key Vault Integration

**Duration**: ~30 minutes  
**Goal**: Secure secrets in Key Vault and use them in ADF linked services

## Overview

Key Vault is Azure's secret management service. It:
- ✅ Stores sensitive data (passwords, API keys, connection strings)
- ✅ Integrates with ADF for secure linked services
- ✅ Manages encryption keys
- ✅ Provides audit logging

### Architecture

```
┌─────────────────────────────────────────┐
│       Azure Data Factory                 │
│                                          │
│  Linked Service → Key Vault Secret      │
│  (ADF reads secrets from KV)            │
└─────────────────────────────────────────┘
         △
         │
┌────────┴──────────────────────────────┐
│     Azure Key Vault                    │
│                                        │
│  Secrets:                              │
│  - StorageAccountKey                   │
│  - StorageAccountName                  │
│  - DatabasePassword (example)          │
└────────────────────────────────────────┘
```

---

## Part 1: Verify Key Vault Setup (Terraform)

The Terraform code from Step 2 already creates:
1. ✅ Azure Key Vault
2. ✅ Stores Storage Account connection string
3. ✅ Stores Storage Account name

**Verify**:
```bash
cd terraform/environments/dev
terraform output key_vault

# Output should show:
# key_vault = {
#   "id" = "/subscriptions/.../Microsoft.KeyVault/vaults/kv-data-pipelines-..."
#   "name" = "kv-data-pipelines-abc123"
#   "uri" = "https://kv-data-pipelines-abc123.vault.azure.net/"
# }
```

---

## Part 2: Review Secrets in Key Vault

### Option A: Azure Portal

1. Go to **Key Vault** in Portal
2. Click **Secrets** in left menu
3. You should see:
   - `StorageAccountKey` (connection string)
   - `StorageAccountName` (account name)

### Option B: Azure CLI

```bash
# List all secrets
az keyvault secret list --vault-name kv-data-pipelines-abc123 --query "[].name" -o table

# Get a secret value (careful—this shows sensitive data!)
az keyvault secret show --vault-name kv-data-pipelines-abc123 --name StorageAccountKey --query value
```

---

## Part 3: Grant Key Vault Access to Data Factory

Data Factory needs permission to read secrets from Key Vault.

### 3a: Using Azure Portal

1. Go to your **Key Vault**
2. Click **Access Policies** in left menu
3. Click **+ Create**
4. **Permissions**:
   - Secret permissions: Select `Get`, `List`
5. **Principal**: 
   - Search for your **Data Factory name** (e.g., `adf-data-pipelines-dev`)
   - Click to select the managed identity
6. Click **Create**

### 3b: Using Terraform

Add this to your `terraform/environments/dev/main.tf`:

```hcl
# Grant Data Factory access to Key Vault
resource "azurerm_key_vault_access_policy" "adf_access" {
  key_vault_id       = module.keyvault.id
  tenant_id          = data.azurerm_client_config.current.tenant_id
  object_id          = module.datafactory.identity[0].principal_id

  secret_permissions = [
    "Get",
    "List"
  ]
}
```

Then apply:
```bash
terraform apply
```

---

## Part 4: Create Linked Service to Key Vault in ADF

Now configure ADF to use Key Vault for secrets.

### Steps:

1. Go to **Data Factory** in Portal
2. Click **Launch Studio** (or **Open**)
3. In Data Factory Studio:
   - Click **Manage** (wrench icon)
   - Click **Linked services**
   - Click **+ New**
4. Search for **Azure Key Vault**
5. Configure:
   - **Name**: `KeyVaultLinkedService`
   - **Subscription**: Select yours
   - **Key Vault name**: Select your Key Vault
   - Click **Create**

---

## Part 5: Update Storage Linked Service to Use Key Vault

Modify the existing Storage Linked Service to reference Key Vault instead of hardcoding the key.

### Steps:

1. In Data Factory Studio:
   - Click **Manage** → **Linked services**
   - Click **StorageLinkedService** (created in Step 1)
   - Click **Edit**
2. Change **Authentication method** to:
   - **Account name + Key from Key Vault**
3. Configure:
   - **Account selection method**: From Azure subscription
   - **Storage account name**: Select your storage account
   - **Account key**:
     - **Linked service**: `KeyVaultLinkedService`
     - **Secret name**: `StorageAccountKey`
4. Click **Test connection** (should succeed)
5. Click **Save**

---

## Part 6: Verify Integration

### Test the Connection

1. In Data Factory Studio:
   - Click **Manage** → **Linked services**
   - Click **StorageLinkedService**
   - Click **Test connection**
   - Should show: **Test connection succeeded**

### Monitor Audit Logs

1. In **Key Vault**:
   - Click **Activity log** (or **Monitoring** → **Diagnostic settings**)
   - You'll see ADF accessing your secrets

---

## Part 7: Best Practices for Key Vault

### 1. Use Managed Identities ✅

Instead of:
```hcl
# ❌ Bad: Store connection strings in plain text
variable "storage_connection_string" {
  default = "DefaultEndpointProtocol=https;..."
}
```

Use:
```hcl
# ✅ Good: Use managed identity
module "keyvault" {
  # ... Key Vault secret
}

# ADF uses managed identity to read from Key Vault
```

### 2. Implement Least Privilege

In Key Vault Access Policies:
- ✅ Only grant `Get` and `List` (not Delete)
- ✅ Scope to specific principals
- ✅ Use managed identities (not service principals with keys)

Example in Terraform:
```hcl
resource "azurerm_key_vault_access_policy" "minimal" {
  key_vault_id       = azurerm_key_vault.kv.id
  tenant_id          = var.tenant_id
  object_id          = azurerm_data_factory.adf.identity[0].principal_id

  secret_permissions = [
    "Get",   # Only what's needed
    "List"   # Not Get, List, Set, Delete all at once
  ]
}
```

### 3. Rotate Secrets Regularly

```bash
# Update a secret
az keyvault secret set --vault-name kv-data-pipelines-abc123 --name StorageAccountKey --value <new_value>
```

### 4. Enable Soft Delete & Purge Protection

In Terraform:
```hcl
resource "azurerm_key_vault" "keyvault" {
  soft_delete_retention_days = 7
  purge_protection_enabled   = true  # Prevent accidental deletion
}
```

### 5. Audit and Monitor

```bash
# View who accessed secrets
az monitor log-analytics query \
  --workspace "your-workspace" \
  --analytics-query "AzureDiagnostics | where ResourceType == 'Microsoft.KeyVault'"
```

---

## Part 8: Add New Secrets

### Add a Database Password (Example)

**In Terraform** (`terraform/environments/dev/main.tf`):

```hcl
module "keyvault" {
  # ...
  secrets = {
    "StorageAccountKey"  = module.storage.connection_string
    "StorageAccountName" = module.storage.name
    "DatabasePassword"   = var.database_password  # Add this
  }
}
```

**In variables.tf**:
```hcl
variable "database_password" {
  description = "Database password"
  type        = string
  default     = ""  # Set via terraform.tfvars or CLI
  sensitive   = true
}
```

**Then apply**:
```bash
terraform plan
terraform apply -var="database_password=MySecurePassword123!"
```

---

## Part 9: Reference Key Vault Secret in ADF Expressions

In ADF Linked Services or pipelines, reference Key Vault secrets:

```json
// In ADF JSON definition
"typeProperties": {
  "connectionString": "@linkedService('KeyVaultLinkedService').secretName('StorageAccountKey')"
}
```

Or in parameter expressions:
```
@pipeline().parameters.secretValue
```

---

## Troubleshooting

### Issue: "Access denied" when ADF tries to read Key Vault

**Solution**: Verify Data Factory has access policy:
```bash
# Check if ADF is in access policies
az keyvault access-policy list --vault-name kv-data-pipelines-abc123
```

### Issue: Secret value shows "****" in Portal

This is intentional—secrets are masked in UI for security.

### Issue: "Test connection failed" in ADF Linked Service

**Solution**:
1. Verify Key Vault Linked Service is created
2. Check Access Policies in Key Vault
3. Restart Data Factory integration runtime

---

## Summary

✅ **Key Vault stores secrets securely**  
✅ **Data Factory uses Managed Identity to access secrets**  
✅ **No hardcoded credentials in code**  
✅ **Audit trails track secret access**  
✅ **Easy secret rotation**  

---

## Key Takea ways

| Component | Purpose |
|-----------|---------|
| **Key Vault** | Secure secret storage |
| **Managed Identity** | ADF's secure credential |
| **Access Policies** | Control who accesses what |
| **Linked Service** | Connection to Key Vault |
| **Secret** | Encrypted value (password, key, etc.) |

---

## Next Steps

➡️ Go to [Step 5: CI/CD Pipeline](Step5-CI-CD-Pipeline.md)

---

## 💡 Additional Resources

- [Azure Key Vault Documentation](https://learn.microsoft.com/en-us/azure/key-vault/)
- [Azure Data Factory Managed Identities](https://learn.microsoft.com/en-us/azure/data-factory/data-factory-managed-identity)
- [Terraform Key Vault Provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/key_vault)
