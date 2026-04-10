#!/bin/bash
# Setup script for Azure Data Pipelines Terraform project
# This script helps set up the Terraform environment

set -e

echo "====================================="
echo "Azure Data Pipelines - Setup Script"
echo "====================================="
echo ""

# Check prerequisites
echo "Checking prerequisites..."

command -v terraform >/dev/null 2>&1 || { echo "❌ Terraform is not installed. Please install it first."; exit 1; }
command -v az >/dev/null 2>&1 || { echo "❌ Azure CLI is not installed. Please install it first."; exit 1; }

echo "✓ Terraform version: $(terraform --version | head -n 1)"
echo "✓ Azure CLI version: $(az --version | grep azure-cli | awk '{print $2}')"

# Check Azure login
echo ""
echo "Checking Azure authentication..."
if az account show > /dev/null 2>&1; then
    echo "✓ Authenticated to Azure"
    SUBSCRIPTION=$(az account show --query id -o tsv)
    ACCOUNT=$(az account show --query name -o tsv)
    echo "  Subscription: $ACCOUNT ($SUBSCRIPTION)"
else
    echo "❌ Not authenticated to Azure. Running 'az login'..."
    az login
fi

# Navigate to dev environment
cd terraform/environments/dev

echo ""
echo "====================================="
echo "Initializing Terraform"
echo "====================================="
echo ""

# Initialize Terraform
echo "Running terraform init..."
terraform init

echo ""
echo "====================================="
echo "Terraform Initialized Successfully!"
echo "====================================="
echo ""

# Show next steps
echo "Next steps:"
echo "1. Update terraform.tfvars with your resource names"
echo "2. Run: terraform plan"
echo "3. Review the plan output"
echo "4. Run: terraform apply"
echo ""
echo "For more details, see docs/Step1-Azure-Portal-Setup.md"

cd - > /dev/null
