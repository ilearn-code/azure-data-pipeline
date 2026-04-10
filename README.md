

# Azure Data Pipelines & DevOps Practice Project

A beginner-friendly hands-on project to learn Azure Data Pipelines, Terraform, and DevOps workflows.

## 📋 Project Overview

This project teaches you how to:
1. **Create Azure resources manually** using Azure Portal UI
2. **Manage infrastructure as code** using Terraform
3. **Import existing resources** into Terraform state
4. **Secure secrets** using Azure Key Vault
5. **Automate deployments** with CI/CD pipelines
6. **Follow DevOps best practices**

## 🎯 What You'll Learn

- ✅ Azure Data Factory (ADF) pipeline basics
- ✅ Azure Storage Account setup
- ✅ Azure Key Vault for secret management
- ✅ Terraform fundamentals and imports
- ✅ Azure DevOps YAML pipelines
- ✅ Infrastructure as Code best practices
- ✅ Remote state management

## 📁 Project Structure

```
data-pipelines-azure-devops-practice/
├── docs/
│   ├── Step1-Azure-Portal-Setup.md        # Manual resource creation guide
│   ├── Step3-Terraform-Import.md          # Import resources to Terraform
│   ├── Step4-KeyVault-Integration.md      # Key Vault setup
│   └── Step6-Best-Practices.md            # DevOps best practices
├── terraform/
│   ├── environments/
│   │   └── dev/                           # Dev environment
│   │       ├── main.tf
│   │       ├── variables.tf
│   │       ├── outputs.tf
│   │       └── terraform.tfvars
│   ├── modules/
│   │   ├── storage/                       # Storage Account module
│   │   ├── keyvault/                      # Key Vault module
│   │   └── datafactory/                   # Data Factory module
│   └── backend.tf                         # Remote state config
├── pipelines/
│   ├── azure-devops-ci-cd.yml            # CI/CD pipeline
│   └── terraform-plan.yml                 # Terraform plan template
├── scripts/
│   ├── setup.sh                           # Setup script
│   └── import-resources.sh                # Terraform import helper
├── sample-app/                            # Tiny CSV generator app
│   ├── generate_sample_csv.py
│   └── output/
└── README.md                              # This file
```

## 🚀 Quick Start

### Prerequisites
- Azure subscription (free tier works)
- Azure CLI installed
- Terraform installed (v1.0+)
- Git installed
- VS Code or preferred editor

### Step 1: Create Azure Resources (Portal UI)
See [docs/Step1-Azure-Portal-Setup.md](docs/Step1-Azure-Portal-Setup.md)

### Step 2: Set Up Terraform
See [terraform/README.md](terraform/README.md)

### Step 3: Import Resources to Terraform
See [docs/Step3-Terraform-Import.md](docs/Step3-Terraform-Import.md)

### Step 4: Integrate Key Vault
See [docs/Step4-KeyVault-Integration.md](docs/Step4-KeyVault-Integration.md)

### Step 5: Create CI/CD Pipeline
See [pipelines/azure-devops-ci-cd.yml](pipelines/azure-devops-ci-cd.yml)

### Step 6: Review Best Practices
See [docs/Step6-Best-Practices.md](docs/Step6-Best-Practices.md)

## 📚 Learning Path

**Beginner**: Start with Steps 1-2 to understand Azure basics  
**Intermediate**: Complete Steps 3-4 to learn infrastructure automation  
**Advanced**: Implement Steps 5-6 for production-ready DevOps workflows

## 💡 Key Concepts

### Azure Data Factory
- Copy pipeline: Source → Sink
- Linked services: Connect to data sources
- Datasets: Define data structure

### Terraform
- Infrastructure as Code (IaC)
- State management
- Resource imports
- Modular design

### Key Vault
- Secret storage
- Access policies
- Linked services integration

### CI/CD
- Automated testing
- Plan-apply workflow
- Approval gates

## 🔐 Security Considerations

- Never commit secrets to Git
- Use `.gitignore` for tfvars files
- Store state remotely (Azure Storage)
- Use managed identities where possible
- Implement RBAC for Key Vault access

## ⚠️ Important Notes

- **Create manually first**: Understand the manual process before automating
- **Cost awareness**: Stop/delete resources when not in use
- **State management**: Terraform state tracks infrastructure—protect it
- **Imports**: We'll show exact commands for each resource type

## 🆘 Troubleshooting

### Common Issues
1. **Terraform state conflicts**: See Step3 guide
2. **ADF linked service errors**: Check Key Vault access policies
3. **CI/CD pipeline failures**: Review pipeline logs in Azure DevOps

## 📖 Additional Resources

- [Azure Terraform Provider Docs](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [Azure Data Factory Documentation](https://learn.microsoft.com/en-us/azure/data-factory/)
- [Terraform Best Practices](https://www.terraform.io/docs/cloud/guides/recommended-practices.html)

## 📝 License

This project is for educational purposes.

---

**Ready to start?** Head to [Step 1: Azure Portal Setup](docs/Step1-Azure-Portal-Setup.md) 🎯
