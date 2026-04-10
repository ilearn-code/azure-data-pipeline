# Step 5: CI/CD Pipeline

**Duration**: ~40 minutes  
**Goal**: Create an Azure DevOps pipeline to automate Terraform deployments

---

## Overview

A CI/CD pipeline automates:
- ✅ Terraform validation (`terraform validate`)
- ✅ Planning changes (`terraform plan`)
- ✅ Applying infrastructure (`terraform apply`)
- ✅ Approval gates before production changes

### Pipeline Flow

```
Code Push
    ↓
Trigger Pipeline
    ↓
Terraform Init
    ↓
Terraform Validate
    ↓
Terraform Plan
    ↓
Manual Approval (optional)
    ↓
Terraform Apply
    ↓
Success/Failure Notification
```

---

## Prerequisites

✅ Azure DevOps project created  
✅ Git repository (Azure Repos or GitHub)  
✅ Service Connection to Azure subscription  
✅ Terraform code in repository (see Step 2)

---

## Part 1: Set Up Azure DevOps Service Connection

This allows the pipeline to authenticate to Azure.

### Steps:

1. In Azure DevOps:
   - Go to **Project settings** (bottom left)
   - Click **Service connections**
   - Click **+ New service connection**
   - Select **Azure Resource Manager**
2. Configure:
   - **Connection name**: `AzureRM-TerraformConnection`
   - **Subscription**: Select your Azure subscription
   - **Resource Group**: Leave empty (if creating new) or select default
3. Click **Save**

**Note**: The service connection name will be used in the pipeline YAML.

---

## Part 2: Create Service Principal for Terraform (Optional but Recommended)

For better security, create a dedicated service principal:

```bash
# Create service principal
az ad sp create-for-rbac \
  --name "terraform-sp" \
  --role Contributor \
  --scopes /subscriptions/{SUBSCRIPTION_ID}

# Output will show:
# {
#   "appId": "...",
#   "password": "...",
#   "tenant": "..."
# }
```

Then create service connection with these credentials:
- **Service Principal ID**: appId
- **Service Principal Key**: password
- **Tenant ID**: tenant

---

## Part 3: Create Pipeline YAML File

Create `.azure-pipelines/terraform-ci-cd.yml` in your repository:

```yaml
# Azure DevOps Pipeline for Terraform
# Triggers on any push to main branch

trigger:
  - main

variables:
  terraformVersion: '1.5.0'
  workingDirectory: '$(System.DefaultWorkingDirectory)/terraform/environments/dev'

stages:
  - stage: Plan
    displayName: 'Terraform Plan'
    jobs:
      - job: TerraformPlan
        displayName: 'Plan Infrastructure Changes'
        pool:
          vmImage: 'ubuntu-latest'
        steps:
          # Step 1: Checkout code
          - checkout: self
            displayName: 'Checkout Repository'

          # Step 2: Install Terraform
          - task: TerraformInstaller@0
            displayName: 'Install Terraform'
            inputs:
              terraformVersion: $(terraformVersion)

          # Step 3: Terraform Format Check (optional)
          - task: TerraformTaskV4@4
            displayName: 'Terraform Format Check'
            inputs:
              command: 'validate'
              workingDirectory: $(workingDirectory)
              backendServiceArm: 'AzureRM-TerraformConnection'
              backendAzureRmResourceGroupName: 'rg-terraform-state'
              backendAzureRmStorageAccountName: 'stterraformstatedev'
              backendAzureRmContainerName: 'tfstate'
              backendAzureRmKey: 'dev.terraform.tfstate'
            continueOnError: true

          # Step 4: Initialize Terraform
          - task: TerraformTaskV4@4
            displayName: 'Terraform Init'
            inputs:
              command: 'init'
              workingDirectory: $(workingDirectory)
              backendServiceArm: 'AzureRM-TerraformConnection'
              backendAzureRmResourceGroupName: 'rg-terraform-state'
              backendAzureRmStorageAccountName: 'stterraformstatedev'
              backendAzureRmContainerName: 'tfstate'
              backendAzureRmKey: 'dev.terraform.tfstate'

          # Step 5: Validate Terraform
          - task: TerraformTaskV4@4
            displayName: 'Terraform Validate'
            inputs:
              command: 'validate'
              workingDirectory: $(workingDirectory)

          # Step 6: Plan Changes
          - task: TerraformTaskV4@4
            displayName: 'Terraform Plan'
            inputs:
              command: 'plan'
              workingDirectory: $(workingDirectory)
              commandOptions: '-out=tfplan'
              environmentServiceNameAzureRM: 'AzureRM-TerraformConnection'

          # Step 7: Publish Plan (for approval)
          - task: PublishBuildArtifacts@1
            displayName: 'Publish Terraform Plan'
            inputs:
              pathToPublish: '$(workingDirectory)'
              artifactName: 'terraform-plan'
            condition: succeeded()

  - stage: Approval
    displayName: 'Manual Approval'
    dependsOn: Plan
    condition: succeeded()
    jobs:
      - job: waitForValidation
        displayName: 'Wait for Approval'
        pool: server
        timeoutInMinutes: 1440  # 24 hours
        steps:
          - task: ManualValidation@0
            displayName: 'Review Terraform Plan'
            inputs:
              notifyUsers: 'your-email@example.com'  # Change this
              instructions: 'Review the Terraform plan. If approved, this will apply changes to dev infrastructure.'

  - stage: Apply
    displayName: 'Terraform Apply'
    dependsOn: Approval
    condition: succeeded()
    jobs:
      - job: TerraformApply
        displayName: 'Apply Infrastructure Changes'
        pool:
          vmImage: 'ubuntu-latest'
        steps:
          # Step 1: Checkout code
          - checkout: self
            displayName: 'Checkout Repository'

          # Step 2: Install Terraform
          - task: TerraformInstaller@0
            displayName: 'Install Terraform'
            inputs:
              terraformVersion: $(terraformVersion)

          # Step 3: Download plan artifact
          - task: DownloadBuildArtifacts@0
            displayName: 'Download Terraform Plan'
            inputs:
              artifactName: 'terraform-plan'
              downloadPath: '$(Pipeline.Workspace)'

          # Step 4: Initialize Terraform (for Apply)
          - task: TerraformTaskV4@4
            displayName: 'Terraform Init'
            inputs:
              command: 'init'
              workingDirectory: $(workingDirectory)
              backendServiceArm: 'AzureRM-TerraformConnection'
              backendAzureRmResourceGroupName: 'rg-terraform-state'
              backendAzureRmStorageAccountName: 'stterraformstatedev'
              backendAzureRmContainerName: 'tfstate'
              backendAzureRmKey: 'dev.terraform.tfstate'

          # Step 5: Apply Changes
          - task: TerraformTaskV4@4
            displayName: 'Terraform Apply'
            inputs:
              command: 'apply'
              workingDirectory: $(workingDirectory)
              commandOptions: '-auto-approve'
              environmentServiceNameAzureRM: 'AzureRM-TerraformConnection'

          # Step 6: Output Results
          - task: TerraformTaskV4@4
            displayName: 'Terraform Output'
            inputs:
              command: 'output'
              workingDirectory: $(workingDirectory)

  - stage: Notification
    displayName: 'Pipeline Summary'
    dependsOn:
      - Apply
    condition: always()
    jobs:
      - job: Summary
        displayName: 'Pipeline Completed'
        pool:
          vmImage: 'ubuntu-latest'
        steps:
          - script: |
              echo "Pipeline completed successfully!"
              echo "Infrastructure is deployed and managed by Terraform."
            displayName: 'Success Message'
            condition: succeeded()
```

---

## Part 4: Create Storage Account for Terraform State

Before running the pipeline, create a storage account for remote state:

```bash
# Create resource group for state
az group create --name rg-terraform-state --location eastus

# Create storage account
az storage account create \
  --resource-group rg-terraform-state \
  --name stterraformstatedev \
  --sku Standard_LRS

# Create container
az storage container create \
  --account-name stterraformstatedev \
  --name tfstate
```

**Note**: Don't commit this to code. Create it manually or in separate pipeline.

---

## Part 5: Push to Repository

1. Create `.azure-pipelines` folder in your repo root
2. Save the YAML file as `.azure-pipelines/terraform-ci-cd.yml`
3. Commit and push:

```bash
git add .azure-pipelines/terraform-ci-cd.yml
git commit -m "Add Terraform CI/CD pipeline"
git push origin main
```

---

## Part 6: Create Pipeline in Azure DevOps

1. In Azure DevOps:
   - Go to **Pipelines** (left menu)
   - Click **+ New pipeline**
   - Select **Azure Repos Git**
   - Select your repository
   - Select **Existing Azure Pipelines YAML file**
   - Path: `.azure-pipelines/terraform-ci-cd.yml`
   - Click **Continue**
   - Click **Save and run**

---

## Part 7: Monitor Pipeline Execution

1. In Azure DevOps:
   - Go to **Pipelines** → **Runs**
   - Click the latest run to view progress

### Expected Flow:

1. ✅ **Stage 1: Plan**
   - Terraform Init
   - Terraform Validate
   - Terraform Plan (shows changes)

2. ⏸️ **Stage 2: Approval**
   - Pipeline waits for manual review
   - Review the plan output
   - Click **Approve** or **Reject**

3. ✅ **Stage 3: Apply**
   - If approved, applies changes to infrastructure
   - Creates/updates resources in Azure

4. ✅ **Stage 4: Notification**
   - Shows completion status

---

## Part 8: Customize Pipeline (Optional)

### Add Email Notifications

Update the approval step:
```yaml
- task: ManualValidation@0
  displayName: 'Review Changes'
  inputs:
    notifyUsers: 'your-email@example.com'
    instructions: 'Review plan before applying'
```

### Add Terraform Destroy Stage

```yaml
- stage: Destroy
  displayName: 'Destroy Infrastructure (Cleanup)'
  jobs:
    - job: TerraformDestroy
      displayName: 'Destroy Resources'
      steps:
        # ... init steps ...
        - task: TerraformTaskV4@4
          displayName: 'Terraform Destroy'
          inputs:
            command: 'destroy'
            workingDirectory: $(workingDirectory)
            commandOptions: '-auto-approve'
            environmentServiceNameAzureRM: 'AzureRM-TerraformConnection'
```

### Add Branch Protection

Create separate pipelines for different branches:
```yaml
trigger:
  - main      # For production
  - develop   # For staging
  - feature/* # For feature branches
```

---

## Troubleshooting

### Issue: "Service connection not found"

**Solution**: Ensure service connection exists in Project settings

```bash
# Verify in Azure DevOps
Home → Project settings → Service connections → AzureRM-TerraformConnection
```

### Issue: "Terraform plan shows changes but shouldn't"

**Solution**: Verify `terraform.tfvars` matches actual resource configuration

### Issue: "Apply fails with permission error"

**Solution**: Verify service principal/connection has Contributor role

```bash
az role assignment list --assignee "terraform-sp"
```

---

## Best Practices

### ✅ Do:
- Use service connections (not personal credentials)
- Implement approval gates
- Store state remotely
- Use variables for sensitive data
- Log all pipeline runs
- Test plan before apply

### ❌ Don't:
- Commit `.tfvars` files with secrets
- Use hardcoded credentials
- Skip the approval stage in production
- Apply without reviewing plan
- Share service principals across teams

---

## Environment-Specific Pipelines

For multiple environments (dev, prod):

```yaml
variables:
  - name: environment
    value: dev

stages:
  - stage: ${{ variables.environment }}
    workingDirectory: '$(System.DefaultWorkingDirectory)/terraform/environments/${{ variables.environment }}'
```

Run separate pipelines with different environment values.

---

## Next Steps

➡️ Go to [Step 6: Best Practices](Step6-Best-Practices.md)

---

## 💡 Additional Resources

- [Azure DevOps Pipelines Documentation](https://learn.microsoft.com/en-us/azure/devops/pipelines/)
- [Terraform Task for Azure Pipelines](https://marketplace.visualstudio.com/items?itemName=ms-devlabs.custom-terraform-tasks)
- [Azure DevOps YAML Schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema)
