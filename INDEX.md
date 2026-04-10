# Project Index & Navigation

## 📍 Overview

This is a complete, beginner-friendly project for learning Azure Data Pipelines and DevOps workflows.

**Total Learning Time**: 3-4 hours for beginners, 2-2.5 hours for intermediate users

**What You'll Learn**:
- ✅ Create Azure resources manually (Portal)
- ✅ Convert to Infrastructure as Code (Terraform)
- ✅ Manage secrets securely (Key Vault)
- ✅ Automate deployments (CI/CD with Azure DevOps)
- ✅ Follow production best practices

---

## 📚 Documentation Structure

### Quick Navigation

| Document | Purpose | Contains |
|----------|---------|----------|
| [README.md](README.md) | Project overview | Goals, structure, quick start |
| [QUICKSTART.md](QUICKSTART.md) | Getting started guide | Paths, checklist, FAQ |
| **[STEP-BY-STEP GUIDES](docs/)** | Learning path | 6 detailed steps |
| [Terraform Code](terraform/) | Infrastructure | Reusable modules, configs |
| [CI/CD Pipeline](pipelines/) | Automation | Azure DevOps YAML |
| [Scripts](scripts/) | Helpers | Setup & import tools |

---

## 🎯 Six-Step Learning Path

### Step 1: Create Azure Resources (Manual)
**File**: [docs/Step1-Azure-Portal-Setup.md](docs/Step1-Azure-Portal-Setup.md)  
**Duration**: 30-45 minutes  
**What**: Create resources using Azure Portal UI

**Contains**:
- Resource Group creation
- Storage Account with containers
- Key Vault with secrets
- Data Factory setup
- ADF linked services
- Simple copy pipeline
- Testing & verification

**Why**: Understanding manual process before automating

---

### Step 2: Terraform Infrastructure as Code
**File**: [terraform/README.md](terraform/README.md)  
**Duration**: 20 minutes (reading only, no hands-on yet)  
**What**: Code to manage all resources

**Contains**:
- [backend.tf](terraform/backend.tf) - Remote state configuration
- [terraform/environments/dev/](terraform/environments/dev/)
  - [main.tf](terraform/environments/dev/main.tf) - Resource definitions
  - [variables.tf](terraform/environments/dev/variables.tf) - Input variables
  - [outputs.tf](terraform/environments/dev/outputs.tf) - Export values
  - [terraform.tfvars](terraform/environments/dev/terraform.tfvars) - Your values
- [terraform/modules/](terraform/modules/) - Reusable components
  - [storage/](terraform/modules/storage/) - Storage Account module
  - [keyvault/](terraform/modules/keyvault/) - Key Vault module
  - [datafactory/](terraform/modules/datafactory/) - Data Factory module

**Why**: IaC makes infrastructure reproducible and version-controlled

---

### Step 3: Import Existing Resources
**File**: [docs/Step3-Terraform-Import.md](docs/Step3-Terraform-Import.md)  
**Duration**: 20-30 minutes  
**What**: Bring Step 1 resources under Terraform management

**Contains**:
- Import command syntax
- Resource ID lookup methods
- Step-by-step import for each resource
- Verification procedures
- Troubleshooting guide

**Helper Script**: [scripts/import-resources.sh](scripts/import-resources.sh)

**Why**: Connect manual resources to IaC before automation

---

### Step 4: Key Vault Integration
**File**: [docs/Step4-KeyVault-Integration.md](docs/Step4-KeyVault-Integration.md)  
**Duration**: 30 minutes  
**What**: Secure secret management & ADF integration

**Contains**:
- Key Vault overview
- Access policy configuration
- ADF access permissions
- Linked service setup
- Secret reference in ADF
- Rotation procedures
- Best practices

**Why**: Production-ready applications need secure credential storage

---

### Step 5: CI/CD Pipeline Automation
**File**: [docs/Step5-CI-CD-Pipeline.md](docs/Step5-CI-CD-Pipeline.md)  
**Duration**: 40 minutes  
**What**: Automated infrastructure deployment

**Contains**:
- Pipeline architecture overview
- Service connection setup
- Azure DevOps configuration
- Pipeline stages:
  - Plan (terraform validate/plan)
  - Approval (manual review)
  - Apply (terraform apply)
  - Notification (completion summary)

**Pipeline YAML**: [pipelines/azure-devops-ci-cd.yml](pipelines/azure-devops-ci-cd.yml)

**Why**: Automation ensures consistency and enables team collaboration

---

### Step 6: DevOps & Terraform Best Practices
**File**: [docs/Step6-Best-Practices.md](docs/Step6-Best-Practices.md)  
**Duration**: 15-20 minutes (reference guide)  
**What**: Production-ready patterns and practices

**Contains**:
- Terraform best practices
  - Project structure
  - Naming conventions
  - Module design
  - Variable organization
- Security best practices
  - Secrets management
  - Managed identities
  - RBAC & access control
  - Network security
- State management
  - Remote backends
  - Locking & versioning
  - Disaster recovery
- CI/CD practices
  - Pipeline design
  - Approval gates
  - Variable management
  - Artifact handling
- Monitoring & cost optimization
- Team collaboration
- Resource tagging
- Testing & validation

**Why**: Best practices prevent issues and ensure maintainability

---

## 🗂️ Detailed File Structure

```
data-pipelines-azure-devops-practice/
│
├── README.md                              ← Project overview & goals
├── QUICKSTART.md                          ← Getting started guide
├── INDEX.md                               ← This file
├── .gitignore                             ← Git exclusions (secrets, state)
│
├── docs/                                  ← Step-by-step guides
│   ├── Step1-Azure-Portal-Setup.md        ← Create resources manually
│   ├── Step3-Terraform-Import.md          ← Convert to IaC
│   ├── Step4-KeyVault-Integration.md      ← Secure secrets
│   ├── Step5-CI-CD-Pipeline.md            ← Automate deployments
│   └── Step6-Best-Practices.md            ← Production patterns
│
├── terraform/                             ← Infrastructure as Code
│   ├── README.md                          ← Terraform guide
│   ├── backend.tf                         ← Remote state config
│   │
│   ├── environments/dev/                  ← Dev environment
│   │   ├── main.tf                        ← Resource definitions
│   │   ├── variables.tf                   ← Input variables
│   │   ├── outputs.tf                     ← Export values
│   │   └── terraform.tfvars               ← Your variable values
│   │
│   └── modules/                           ← Reusable components
│       ├── storage/                       ← Storage Account
│       │   ├── main.tf
│       │   ├── variables.tf
│       │   └── outputs.tf
│       ├── keyvault/                      ← Key Vault
│       │   ├── main.tf
│       │   ├── variables.tf
│       │   └── outputs.tf
│       └── datafactory/                   ← Data Factory
│           ├── main.tf
│           ├── variables.tf
│           └── outputs.tf
│
├── pipelines/                             ← CI/CD Automation
│   └── azure-devops-ci-cd.yml             ← Azure DevOps pipeline
│
├── scripts/                               ← Helper scripts
│   ├── setup.sh                           ← Initialize Terraform
│   └── import-resources.sh                ← Import helper
│
└── .prompt/                               ← Project prompt (original requirements)
    └── main.md
```

---

## 🚀 Quick Start Links

### By Experience Level

**Never used AWS/Azure?**
1. Start: [QUICKSTART.md](QUICKSTART.md) → Path 1: Absolute Beginner
2. First: [Step 1: Portal Setup](docs/Step1-Azure-Portal-Setup.md)

**Used Terraform before?**
1. Start: [QUICKSTART.md](QUICKSTART.md) → Path 2: Intermediate
2. First: [Step 3: Import Resources](docs/Step3-Terraform-Import.md)

**DevOps experience?**
1. Start: [QUICKSTART.md](QUICKSTART.md) → Path 3: Advanced
2. First: [Step 5: CI/CD Pipeline](docs/Step5-CI-CD-Pipeline.md)

---

## 📖 How to Use This Project

### Reading Documentation
1. Start with [QUICKSTART.md](QUICKSTART.md) to choose your path
2. Follow the step-by-step guides in order
3. Each guide has:
   - **Overview**: What you'll learn
   - **Prerequisites**: What you need
   - **Step-by-step**: Detailed instructions
   - **Verification**: How to confirm success
   - **Troubleshooting**: Common issues & solutions

### Using Terraform Code
1. Navigate to `terraform/environments/dev/`
2. Update `terraform.tfvars` with your values
3. Run commands in order:
   ```bash
   terraform init      # Initialize
   terraform plan      # Preview changes
   terraform apply     # Create resources
   ```

### Setting Up CI/CD Pipeline
1. Review [Step 5: CI/CD Pipeline](docs/Step5-CI-CD-Pipeline.md)
2. Copy [pipelines/azure-devops-ci-cd.yml](pipelines/azure-devops-ci-cd.yml) to your repo
3. Create service connection in Azure DevOps
4. Create pipeline referencing the YAML file

### Running Helper Scripts
```bash
# Setup Terraform
./scripts/setup.sh

# Import existing resources
./scripts/import-resources.sh
```

---

## 🎓 Learning Outcomes

After completing this project, you'll be able to:

✅ **Create cloud resources** using Azure Portal  
✅ **Define infrastructure as code** using Terraform  
✅ **Manage existing resources** with Terraform imports  
✅ **Secure credentials** using Key Vault  
✅ **Automate deployments** with CI/CD pipelines  
✅ **Follow DevOps best practices** for production use  
✅ **Troubleshoot issues** and read error messages  
✅ **Collaborate** with teams on IaC projects  

---

## 🔑 Key Concepts

### Azure Data Factory
- **Purpose**: Orchestrate data pipelines (ETL/ELT)
- **In this project**: Copy data between storage containers
- **Learn more**: [Azure Data Factory Docs](https://learn.microsoft.com/en-us/azure/data-factory/)

### Terraform
- **Purpose**: Infrastructure as Code (IaC)
- **In this project**: Define Azure resources in code
- **Learn more**: [Terraform Docs](https://www.terraform.io/docs/)

### Azure Key Vault
- **Purpose**: Secure secret management
- **In this project**: Store storage keys and credentials
- **Learn more**: [Key Vault Docs](https://learn.microsoft.com/en-us/azure/key-vault/)

### Azure DevOps
- **Purpose**: CI/CD and collaboration platform
- **In this project**: Automate Terraform deployments
- **Learn more**: [Azure DevOps Docs](https://learn.microsoft.com/en-us/azure/devops/)

---

## 💡 Pro Tips

1. **Start simple**: Complete Step 1 before moving to automation
2. **Review plans**: Always review plan output before applying
3. **Protect state**: Use remote backends in production
4. **Document changes**: Commit Terraform code to Git
5. **Test first**: Test in dev before production
6. **Monitor costs**: Check resource costs regularly
7. **Rotate secrets**: Periodically update Key Vault secrets
8. **Review logs**: Check pipeline execution logs for issues

---

## ❓ FAQ

**Q: Which step should I start with?**  
A: Always start with [QUICKSTART.md](QUICKSTART.md). It'll guide you based on your experience.

**Q: Can I skip steps?**  
A: Steps 1 and 3 are essential. Others build on these foundations.

**Q: How much will this cost?**  
A: Approximately $2-5 per day. Delete resources when done to minimize costs.

**Q: What if I make a mistake?**  
A: Run `terraform destroy` to delete everything, then start fresh.

**Q: Can I use for production?**  
A: This is a learning project. For production, follow Step 6 best practices and customize accordingly.

**Q: How do I contribute improvements?**  
A: This is a reference project. You can use it as a template for your own projects.

---

## 🔗 External Resources

### Official Documentation
- [Azure Portal](https://portal.azure.com)
- [Azure CLI Documentation](https://learn.microsoft.com/cli/azure/)
- [Terraform Registry](https://registry.terraform.io/)
- [Azure Terraform Provider](https://registry.terraform.io/providers/hashicorp/azurerm/)

### Learning Platforms
- [Microsoft Learn](https://learn.microsoft.com/)
- [A Cloud Guru](https://acloudguru.com/)
- [Pluralsight](https://www.pluralsight.com/)

### Community
- [Azure Community](https://techcommunity.microsoft.com/t5/azure/ct/azure)
- [Stack Overflow - Azure](https://stackoverflow.com/questions/tagged/azure)
- [Terraform Community](https://discuss.hashicorp.com/c/terraform/)

---

## 🚦 Getting Help

If you get stuck:

1. **Check Troubleshooting**: Each guide has a troubleshooting section
2. **Read error message**: Azure/Terraform errors are usually specific
3. **Search documentation**: Official docs have most answers
4. **Check logs**: Pipeline logs show what went wrong
5. **Ask community**: Stack Overflow, Reddit communities are helpful

---

## ✅ Completion Checklist

Track your progress:

- [ ] Read [QUICKSTART.md](QUICKSTART.md)
- [ ] Complete [Step 1: Azure Portal](docs/Step1-Azure-Portal-Setup.md)
- [ ] Review [Step 2: Terraform Code](terraform/README.md)
- [ ] Complete [Step 3: Import Resources](docs/Step3-Terraform-Import.md)
- [ ] Complete [Step 4: Key Vault](docs/Step4-KeyVault-Integration.md)
- [ ] Complete [Step 5: CI/CD Pipeline](docs/Step5-CI-CD-Pipeline.md)
- [ ] Review [Step 6: Best Practices](docs/Step6-Best-Practices.md)
- [ ] Customize code for your needs
- [ ] Set up for your own projects

---

## 📝 Notes

- This project uses **dev** environment (safe for learning)
- Never commit secrets to Git (use `.gitignore`)
- Always clean up resources when done (cost control)
- Follow security best practices (Step 6)
- Document your changes (version control)

---

## 🎉 Ready to Start?

### Next Steps:
1. **If new to cloud**: Go to [QUICKSTART.md](QUICKSTART.md)
2. **If experienced**: Go to [Step 3: Terraform Import](docs/Step3-Terraform-Import.md)
3. **If DevOps focused**: Go to [Step 5: CI/CD Pipeline](docs/Step5-CI-CD-Pipeline.md)

---

**Happy Learning!** 🚀

*For questions or feedback, check the documentation in order. Most issues are covered in the guides.*
