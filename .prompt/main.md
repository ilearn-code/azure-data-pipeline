You are an expert Azure DevOps and Terraform engineer.

I want to create a beginner-friendly hands-on project to practice Azure Data Pipelines and DevOps workflows.

Goal:
1. First create Azure resources manually using Azure Portal (UI).
2. Then import those resources into Terraform (Infrastructure as Code).
3. Use best practices for DevOps including Key Vault, CI/CD, and modular Terraform.

Project Requirements:

Step 1: Azure Resources (created via UI)
- Resource Group
- Azure Data Factory (ADF)
- Azure Storage Account (for pipeline data)
- Azure Key Vault (to store secrets like storage keys)
- Basic pipeline in ADF (copy data from one container to another)

Step 2: Terraform Setup
- Write Terraform code to manage:
  - Resource Group
  - Storage Account
  - Data Factory
  - Key Vault
- Use azurerm provider
- Use variables and separate files (main.tf, variables.tf, outputs.tf)

Step 3: Import Existing Resources
- Show how to use `terraform import` for each resource created via UI
- Provide exact import commands
- Ensure Terraform state matches real infrastructure

Step 4: Key Vault Integration
- Store a secret in Key Vault (e.g., storage account key)
- Reference Key Vault secret in Terraform
- Show how ADF can use Key Vault for linked services

Step 5: CI/CD Pipeline
- Create a basic Azure DevOps pipeline (YAML)
- Steps:
  - Terraform init
  - Terraform validate
  - Terraform plan
  - Terraform apply (manual approval)

Step 6: Best Practices
- Use remote backend (Azure Storage for tfstate)
- Use environment variables securely
- Follow modular structure (modules if possible)

Output Format:
- Step-by-step guide
- Terraform code snippets
- CLI commands
- Folder structure
- Tips for beginners

Keep it simple and practical for learning DevOps + Azure Data Engineering basics.