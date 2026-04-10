# Step 6: DevOps & Terraform Best Practices

**Duration**: Reference guide (~15-20 min read)  
**Goal**: Learn industry best practices for production-ready infrastructure

---

## Overview

This guide covers:
- ✅ Terraform best practices
- ✅ Security & secrets management
- ✅ State management
- ✅ CI/CD pipeline design
- ✅ Monitoring & cost optimization

---

## 1. Terraform Best Practices

### 1.1 Project Structure

**Good Structure**:
```
terraform/
├── environments/
│   ├── dev/
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   └── terraform.tfvars
│   └── prod/
│       ├── main.tf
│       ├── variables.tf
│       ├── outputs.tf
│       └── terraform.tfvars
├── modules/
│   ├── storage/
│   ├── keyvault/
│   └── datafactory/
├── backend.tf
└── versions.tf

# versions.tf example:
terraform {
  required_version = ">= 1.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.60"
    }
  }
}
```

### 1.2 Variable Naming Conventions

**Good**:
```hcl
variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
}

variable "storage_account_tier" {
  description = "Storage account tier (Standard or Premium)"
  type        = string
  default     = "Standard"
  
  validation {
    condition     = contains(["Standard", "Premium"], var.storage_account_tier)
    error_message = "Must be Standard or Premium"
  }
}
```

**Bad**:
```hcl
# ❌ No description
variable "rg" {
  type = string
}

# ❌ No validation
variable "sku" {
  type    = string
  default = "any-value"
}
```

### 1.3 Output Organization

```hcl
# Group related outputs
output "resource_group" {
  description = "Resource Group details"
  value = {
    id       = azurerm_resource_group.main.id
    name     = azurerm_resource_group.main.name
    location = azurerm_resource_group.main.location
  }
}

# Mark sensitive outputs
output "storage_connection_string" {
  value     = azurerm_storage_account.storage.primary_connection_string
  sensitive = true  # Hides from logs
}
```

### 1.4 Module Best Practices

**Single Responsibility**:
```hcl
# ✅ Good: Each module has one purpose
modules/
├── storage/          # Only storage account
├── keyvault/         # Only Key Vault
└── databricks/       # Only Databricks
```

**Not**:
```
# ❌ Bad: Module does too much
modules/
└── data_platform/    # Storage + KV + ADF + Databricks
```

**Reusable Modules**:
```hcl
# ✅ Use variables for flexibility
module "storage" {
  source = "./modules/storage"
  
  storage_account_name = var.storage_account_name
  containers          = var.storage_containers
  location            = var.location
}

# Apply multiple times with different configs
module "dev_storage" {
  source = "./modules/storage"
  storage_account_name = "storagedev"
}

module "prod_storage" {
  source = "./modules/storage"
  storage_account_name = "storageprod"
}
```

---

## 2. Security Best Practices

### 2.1 Secrets Management

**Never do this**:
```hcl
# ❌ NEVER hardcode secrets
variable "storage_connection_string" {
  default = "DefaultEndpointProtocol=https;AccountName=myaccount;..."
}

# ❌ NEVER commit .tfvars with secrets
terraform.tfvars  # This file should be in .gitignore
```

**Do this instead**:
```hcl
# ✅ Use Key Vault or environment variables
module "keyvault" {
  source = "./modules/keyvault"
  secrets = {
    "StorageKey" = var.storage_key
  }
}

# Set via:
# 1. Environment variables: export TF_VAR_storage_key="..."
# 2. CLI flags: terraform apply -var="storage_key=..."
# 3. .env files (with proper .gitignore)
```

### 2.2 Managed Identities

**Use Managed Identity** (not service principals with keys):

```hcl
# ✅ Good: Managed Identity
resource "azurerm_data_factory" "adf" {
  identity {
    type = "SystemAssigned"  # Azure manages the credentials
  }
}

# ADF can access Key Vault without storing any key
resource "azurerm_key_vault_access_policy" "adf" {
  object_id = azurerm_data_factory.adf.identity[0].principal_id
  # ...
}
```

**Not**:
```hcl
# ❌ Bad: Storing credentials
variable "service_principal_id" {
  # Storing this here is insecure
}

variable "service_principal_secret" {
  # ❌ NEVER store passwords in code
}
```

### 2.3 Access Control (RBAC)

```hcl
# ✅ Good: Grant minimal permissions
resource "azurerm_role_assignment" "adf_kv_reader" {
  scope              = azurerm_key_vault.kv.id
  role_definition_name = "Key Vault Secrets User"  # Read-only
  principal_id       = azurerm_data_factory.adf.identity[0].principal_id
}

# Not:
# ❌ Owner/Contributor (too much access)
```

### 2.4 Network Security

```hcl
# ✅ Good: Restrict to HTTPS only
resource "azurerm_storage_account" "storage" {
  https_traffic_only_enabled = true
  min_tls_version           = "TLS1_2"
}

# ✅ Good: Enable firewalls
resource "azurerm_key_vault" "kv" {
  network_acl {
    bypass       = "AzureServices"
    default_action = "Deny"  # Deny by default
  }
}
```

---

## 3. State Management

### 3.1 Remote State (Critical!)

**Local state** (`terraform.tfstate`) is:
- ❌ Insecure (sits on your machine)
- ❌ Not shared (only you see it)
- ❌ Risk of corruption/loss
- ❌ Not suitable for team/production

**Remote state** (Azure Storage) is:
- ✅ Centralized (located in Azure)
- ✅ Shared (entire team accesses)
- ✅ Backed up (Azure handles it)
- ✅ Locked (prevents concurrent edits)
- ✅ Encrypted (at rest)

### 3.2 Configure Remote Backend

```hcl
# backend.tf
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-terraform-state"
    storage_account_name = "stterraformstate"
    container_name       = "tfstate"
    key                  = "dev.terraform.tfstate"
  }
}
```

Create storage for state:
```bash
# One-time setup
az group create --name rg-terraform-state --location eastus
az storage account create --resource-group rg-terraform-state --name stterraformstate
az storage container create --account-name stterraformstate --name tfstate
```

### 3.3 Protect State

**Enable versioning**:
```bash
az storage account blob-service-properties update \
  --account-name stterraformstate \
  --enable-change-feed true \
  --enable-versioning true
```

**Enable encryption**:
```bash
# Azure handles this automatically for storage accounts
# Ensure: Encryption in transit (HTTPS) + at rest (Azure-managed keys)
```

**Restrict access**:
```
Storage Account > Access Control (IAM)
- Grant access only to Terraform service principal
- Avoid public access
```

### 3.4 State Locking

Remote state automatically locks when apply is running:

```bash
# If somehow locked (stuck)
terraform force-unlock <LOCK_ID>

# View locks (if needed)
terraform state list
terraformin force-unlock
```

---

## 4. CI/CD Pipeline Best Practices

### 4.1 Pipeline Stages

**Recommended stages**:

```yaml
Plan → Review/Approve → Apply → Test → Notify
```

### 4.2 Environment Separation

```
dev (faster deploys, easier rollback)
  ├─ Auto-approve
  └─ Fast feedback

staging (mimics production)
  ├─ Manual approval
  └─ Run integration tests

prod (critical)
  ├─ Strict approval (2 people)
  └─ Smoke tests
```

### 4.3 Approval Gates

```yaml
- stage: Approval
  jobs:
    - job: waitForValidation
      pool: server
      steps:
        - task: ManualValidation@0
          inputs:
            notifyUsers: 'lead@company.com;reviewer@company.com'
            instructions: 'Review plan changes before applying'
```

### 4.4 Variable Management

**Don't**:
```yaml
# ❌ Hardcoding in pipeline
- script: terraform apply -var="password=mypassword123"
```

**Do**:
```yaml
# ✅ Use Azure DevOps variable groups (encrypted)
variables:
  - group: terraform-secrets

# Or
stages:
  - stage: Deploy
    variables:
      - name: TF_VAR_storage_key
        value: $[ variables.storageKey ]  # From variable group
```

### 4.5 Artifact Management

```yaml
# Save plan for later apply
- task: PublishBuildArtifacts@1
  inputs:
    pathToPublish: '$(workingDirectory)/tfplan'
    artifactName: 'tf-plan-$(System.JobId)'

# Later collect for apply
- task: DownloadBuildArtifacts@0
  inputs:
    artifactName: 'tf-plan-$(System.JobId)'
```

---

## 5. Resource Tagging

**Always tag resources**:

```hcl
# Consistent tagging
locals {
  common_tags = {
    Environment = var.environment
    Project     = var.project_name
    ManagedBy   = "Terraform"
    CostCenter  = var.cost_center
    CreatedDate = timestamp()
  }
}

resource "azurerm_resource_group" "main" {
  tags = local.common_tags
}

# Every resource inherits tags
resource "azurerm_storage_account" "storage" {
  tags = local.common_tags
}
```

**Benefits**:
- ✅ Track costs per project
- ✅ Filter resources in Azure Portal
- ✅ Automate cleanup
- ✅ Compliance auditing

---

## 6. Monitoring & Logging

### 6.1 Enable Diagnostics

```hcl
resource "azurerm_monitor_diagnostic_setting" "kv_diagnostics" {
  name               = "kv-diagnostics"
  target_resource_id = azurerm_key_vault.keyvault.id

  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id

  enabled_log {
    category = "AuditEvent"
  }

  metric {
    category = "AllMetrics"
  }
}
```

### 6.2 Terraform Logging

```bash
# Verbose logging
export TF_LOG=DEBUG
export TF_LOG_PATH=./terraform.log

terraform apply
```

### 6.3 Pipeline Logging

```yaml
# Log all Terraform output
- script: terraform plan | tee tfplan.txt
  displayName: 'Terraform Plan (Logged)'
```

---

## 7. Cost Optimization

### 7.1 Preview Costs

```bash
# Use cost estimation (Infracost integration)
infracost breakdown --tfplan tfplan.json
```

### 7.2 Shutdown Non-Production Resources

```hcl
# Tag for cleanup
locals {
  auto_shutdown = var.environment == "dev" ? true : false
}

resource "azurerm_management_lock" "prevent_delete_prod" {
  count              = var.environment == "prod" ? 1 : 0
  name               = "prod-protection"
  scope              = azurerm_resource_group.main.id
  lock_level         = "CanNotDelete"
  notes              = "Production resource"
}
```

---

## 8. Documentation

### 8.1 README Template

```markdown
# Infrastructure Code

## Overview
Brief description of what this infrastructure does

## Prerequisites
- Terraform 1.0+
- Azure CLI
- Service connection to Azure

## Variables
| Name | Type | Default | Description |
|------|------|---------|-------------|
| environment | string | dev | Environment name |
| location | string | eastus | Azure region |

## Outputs
| Name | Description |
|------|-------------|
| resource_group_id | ID of resource group |

## Usage
```bash
terraform plan
terraform apply
```

## Troubleshooting
...
```

### 8.2 Code Comments

```hcl
# ✅ Good: Explain WHY
resource "azurerm_storage_account" "storage" {
  # Using Standard tier for cost efficiency in dev
  # Production uses Premium for better performance
  account_tier = var.environment == "prod" ? "Premium" : "Standard"
}

# Not: ❌ Obvious comments
# Create storage account
resource "azurerm_storage_account" "storage" {
}
```

---

## 9. Testing & Validation

### 9.1 Format & Validate

```bash
# Format check
terraform fmt -check

# Validate syntax
terraform validate

# Security scanning (tfsec)
tfsec .

# Policy as code (Sentinel)
sentinel test
```

### 9.2 Plan Review Checklist

Before `terraform apply`, review:

- [ ] Plan shows expected resources
- [ ] No unexpected destroys
- [ ] Sensitive values are masked
- [ ] Resource names match conventions
- [ ] All tags are present
- [ ] Costs are within budget

### 9.3 CI/CD Validation

```yaml
- script: terraform fmt -check
  displayName: 'Check Format'

- script: terraform validate
  displayName: 'Validate Configuration'

- task: TerraformSecurityScan@0
  displayName: 'Security Scan'
```

---

## 10. Disaster Recovery

### 10.1 Backup Plan

1. **State backup** (automatic with Azure Storage)
2. **Code backup** (use Git)
3. **Version history** (Git branches)

### 10.2 Rollback Procedure

```bash
# If bad apply happens:

# 1. Review Git history
git log --oneline

# 2. Revert code changes
git revert <commit>

# 3. Plan & apply rollback
terraform plan   # Should show reverting changes
terraform apply  # Restores previous state
```

### 10.3 Terraform Refresh

```bash
# Sync state with actual Azure
terraform refresh

# Shows any manual changes in Portal
terraform plan
```

---

## 11. Team Best Practices

### 11.1 Code Review

Before merging Terraform changes:
- [ ] Reviewed plan output
- [ ] Approved by team lead
- [ ] Tested in dev first
- [ ] No secrets in code

### 11.2 Naming Conventions

```
Resource Group:   rg-<project>-<env>
Storage Account:  st<project><env>
Key Vault:        kv-<project>-<env>
Data Factory:     adf-<project>-<env>
```

### 11.3 Branching Strategy

```
main (production code)
  └─ staging (pre-production)
      └─ develop (development features)
          └─ feature/* (individual features)
```

Each branch triggers appropriate pipeline stage.

---

## Checklist: Production-Ready

- [ ] Infrastructure as Code (Terraform) ✅
- [ ] Remote state backend configured ✅
- [ ] Managed identities (not API keys) ✅
- [ ] All secrets in Key Vault ✅
- [ ] RBAC configured (least privilege) ✅
- [ ] Monitoring & logging enabled ✅
- [ ] CI/CD pipeline with approvals ✅
- [ ] Documentation complete ✅
- [ ] Cost tags applied ✅
- [ ] Disaster recovery plan ✅

---

## Quick Reference

| Topic | Do | Don't |
|-------|-------|--------|
| **Secrets** | Store in Key Vault | Hardcode or commit |
| **State** | Store remotely | Keep locally |
| **Access** | Use managed identity | Store service principal keys |
| **Approvals** | Manual gate in production | Auto-approve production |
| **Logs** | Enable & monitor | Ignore |
| **Tags** | Add to every resource | Skip tagging |
| **Testing** | Run validation in CI | Skip validation |
| **Docs** | Keep up-to-date | Leave outdated |

---

## Summary

### ✅ Best Practices Summary

1. **Organization**: Modular structure, clear naming
2. **Security**: Key Vault, managed identities, RBAC
3. **State**: Remote backend, encryption, locking
4. **CI/CD**: Approval gates, artifact tracking
5. **Monitoring**: Logging, diagnostics, alerts
6. **Documentation**: README, comments, examples
7. **Testing**: Format, validation, security scans
8. **Disaster Recovery**: Backups, rollback procedures

---

## Additional Resources

- [Terraform Best Practices](https://www.terraform.io/docs/cloud/guides/recommended-practices.html)
- [Azure Security Baseline](https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/azure-security-benchmark)
- [Cloud Adoption Framework](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/)
- [FinOps Framework](https://www.finops.org/)

---

**Congratulations! You now have production-ready infrastructure automation knowledge.** 🎉
