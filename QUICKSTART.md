# Quick Start Guide

Welcome! This is your practical guide to learning Azure Data Pipelines, Terraform, and DevOps workflows.

---

## 🎯 Choose Your Path

### Path 1: Absolute Beginner
**Time**: 3-4 hours  
**Prerequisites**: Azure account, basic cloud knowledge

Follow in order:
1. [Step 1: Create Azure Resources (Portal UI)](../docs/Step1-Azure-Portal-Setup.md) ← **START HERE**
2. [Step 2: Terraform Setup](../docs/) (see README for details)
3. [Step 3: Import Resources to Terraform](../docs/Step3-Terraform-Import.md)
4. [Step 6: Best Practices](../docs/Step6-Best-Practices.md)

### Path 2: Intermediate
**Time**: 2-3 hours  
**Prerequisites**: Familiar with Terraform

Follow:
1. [Step 1: Create Azure Resources (Portal UI)](../docs/Step1-Azure-Portal-Setup.md)
2. [Step 3: Import Resources to Terraform](../docs/Step3-Terraform-Import.md)
3. [Step 4: Key Vault Integration](../docs/Step4-KeyVault-Integration.md)
4. [Step 6: Best Practices](../docs/Step6-Best-Practices.md)

### Path 3: Advanced
**Time**: 2 hours  
**Prerequisites**: Terraform + AzureDevOps experience

Follow:
1. [Step 4: Key Vault Integration](../docs/Step4-KeyVault-Integration.md)
2. [Step 5: CI/CD Pipeline](../docs/Step5-CI-CD-Pipeline.md)
3. [Step 6: Best Practices](../docs/Step6-Best-Practices.md)

---

## 📚 Complete Documentation

| Step | Topic | Duration | Link |
|------|-------|----------|------|
| 1 | Create Azure Resources (Portal) | 30-45 min | [Step1-Azure-Portal-Setup.md](../docs/Step1-Azure-Portal-Setup.md) |
| 2 | Terraform Infrastructure as Code | (in README) | [Terraform Setup](../README.md#step-2-set-up-terraform) |
| 3 | Import Existing Resources | 20-30 min | [Step3-Terraform-Import.md](../docs/Step3-Terraform-Import.md) |
| 4 | Key Vault & Secrets | 30 min | [Step4-KeyVault-Integration.md](../docs/Step4-KeyVault-Integration.md) |
| 5 | CI/CD Automation | 40 min | [Step5-CI-CD-Pipeline.md](../docs/Step5-CI-CD-Pipeline.md) |
| 6 | Best Practices | 15-20 min | [Step6-Best-Practices.md](../docs/Step6-Best-Practices.md) |

---

## 🚀 Getting Started Right Now

### 1. Ensure Prerequisites

Check you have:
```bash
✓ Azure account (free tier works)
✓ Azure CLI:      az --version
✓ Terraform:      terraform --version
✓ Git:            git --version
✓ Text editor:    VS Code or similar
```

### 2. Authenticate to Azure

```bash
az login
# This opens browser to authenticate
# After login, you'll see your subscriptions
```

### 3. Follow Step 1

Head to → **[Step 1: Create Azure Resources in Portal](../docs/Step1-Azure-Portal-Setup.md)**

---

## 💡 Key Concepts Overview

### Azure Data Factory (ADF)
- **What**: Managed data integration service
- **Why**: Orchestrate ETL/ELT pipelines
- **Example**: Copy data from Storage → Data Lake

### Terraform
- **What**: Infrastructure as Code (IaC) tool
- **Why**: Define infrastructure in code, version control it
- **Example**: Create Storage Account with one command

### Azure Key Vault
- **What**: Secrets management service
- **Why**: Store passwords, keys securely
- **Example**: Store storage account key, access from ADF

### Azure DevOps
- **What**: CI/CD and project management platform
- **Why**: Automate testing and deployment
- **Example**: Auto-deploy infrastructure on code push

---

## ❓ Frequently Asked Questions

**Q: Can I skip any steps?**  
A: Step 1 is essential for understanding manual process. Step 3 is needed to managed created resources. Others are recommended but optional for basic learning.

**Q: How long does this take?**  
A: 3-4 hours for absolute beginners, 2 hours for those with some experience.

**Q: Will this cost money?**  
A: Yes, you'll incur Azure charges. Free tier resources include 1 Data Factory, but storage and Key Vault have minimal costs. Est. $2-5/day. Delete resources when done to save money.

**Q: What if I get stuck?**  
A: See "Troubleshooting" sections in each guide. Also check Azure documentation links provided.

**Q: Can I use production resources for learning?**  
A: NO! Use the `dev` environment only. Never test on production infrastructure.

**Q: How do I clean up?**  
A: Run `terraform destroy` to delete all resources. Or delete resource group in Azure Portal.

---

## 📋 Project Structure

```
data-pipelines-azure-devops-practice/
├── docs/
│   ├── Step1-Azure-Portal-Setup.md       ← Manual resource creation
│   ├── Step3-Terraform-Import.md         ← Automate existing resources
│   ├── Step4-KeyVault-Integration.md     ← Secure secrets
│   ├── Step5-CI-CD-Pipeline.md           ← Automate deployments
│   └── Step6-Best-Practices.md           ← Production practices
│
├── terraform/
│   ├── backend.tf                        ← Remote state config
│   ├── environments/dev/
│   │   ├── main.tf                       ← Resource definitions
│   │   ├── variables.tf                  ← Input variables
│   │   ├── outputs.tf                    ← Output values
│   │   └── terraform.tfvars              ← Variable values
│   └── modules/
│       ├── storage/                      ← Reusable storage module
│       ├── keyvault/                     ← Reusable Key Vault module
│       └── datafactory/                  ← Reusable ADF module
│
├── pipelines/
│   └── azure-devops-ci-cd.yml            ← CI/CD pipeline definition
│
├── scripts/
│   ├── setup.sh                          ← Setup script
│   └── import-resources.sh               ← Import helper script
│
├── README.md                             ← Main project overview
├── QUICKSTART.md                         ← This file
└── .gitignore                            ← Git exclusions
```

---

## 🎓 Learning Objectives

By the end of this project, you'll understand:

✅ **Manual Cloud**: Creating resources via Azure Portal UI  
✅ **Infrastructure as Code**: Defining infrastructure in Terraform  
✅ **Imports**: Converting manual resources to IaC  
✅ **Secrets Management**: Using Key Vault for secure credential storage  
✅ **Automation**: CI/CD pipelines with Azure DevOps  
✅ **Best Practices**: Production-ready infrastructure patterns  

---

## 🔗 Useful Links

### Official Documentation
- [Azure Data Factory Docs](https://learn.microsoft.com/en-us/azure/data-factory/)
- [Terraform Documentation](https://www.terraform.io/docs/)
- [Azure DevOps Documentation](https://learn.microsoft.com/en-us/azure/devops/)
- [Azure Key Vault Docs](https://learn.microsoft.com/en-us/azure/key-vault/)

### Terraform Providers
- [Azure Provider (azurerm)](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)

### Learning Resources
- [Cloud Adoption Framework](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/)
- [Azure Security Best Practices](https://learn.microsoft.com/en-us/security/benchmark/azure/)

---

## ✅ Pre-Flight Checklist

Before starting Step 1, verify:

- [ ] Azure account is active and you can login
- [ ] Have an active Azure subscription with spend limit set
- [ ] Azure CLI is installed (`az --version`)
- [ ] Terraform is installed (`terraform --version`)
- [ ] Git is installed (`git --version`)
- [ ] Have a text editor ready (VS Code, etc.)
- [ ] Can access Azure Portal
- [ ] Can create resources in your subscription

---

## 🎯 Next Step

**Ready?** Go to → **[Step 1: Create Azure Resources in Portal](../docs/Step1-Azure-Portal-Setup.md)**

---

## 💬 Need Help?

Each guide has a **Troubleshooting** section. Check there first, then:
1. Review Azure documentation (links provided in each guide)
2. Check error messages carefully (they're descriptive!)
3. Search Azure forums for similar issues
4. Ask in community channels (Reddit r/azure, Stack Overflow)

---

**Happy Learning! 🚀**

---

*Last Updated: 2024*  
*Project Purpose: Educational - Learn Azure, Terraform, and DevOps through hands-on practice*
