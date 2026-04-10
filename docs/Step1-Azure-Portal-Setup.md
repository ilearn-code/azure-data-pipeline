# Step 1: Create Azure Resources via Azure Portal

**Duration**: ~30-45 minutes  
**Goal**: Manually create all required resources using Azure Portal UI

## Overview

In this step, you'll create resources through the Azure Portal to understand:
- How each resource works
- Dependencies between resources
- Configuration basics

This manual process is important before automating with Terraform!

---

## Prerequisites

✅ Azure Account (free tier is fine)  
✅ Logged into [Azure Portal](https://portal.azure.com)

---

## Task 1: Create Resource Group

A Resource Group is a container for all your resources.

### Steps:
1. Go to [Azure Portal](https://portal.azure.com)
2. Click **Create a resource** (or search for "Resource Group")
3. **Create resource group** page:
   - **Subscription**: Select your subscription
   - **Resource group name**: `rg-data-pipelines-dev`
   - **Region**: `East US` (or your preferred region)
4. Click **Review + Create** → **Create**

### Verify
- You should see the resource group in the list at: **Home → Resource groups**

---

## Task 2: Create Storage Account

Storage Account holds your data (blob containers, tables, queues).

### Steps:
1. Search for **Storage accounts** in Portal
2. Click **+ Create**
3. **Basics** tab:
   - **Resource group**: `rg-data-pipelines-dev`
   - **Storage account name**: `stdtpdev` + unique suffix (e.g., `stdtpdev12345`)
   - **Region**: Same as resource group (East US)
   - **Performance**: Standard
   - **Redundancy**: Locally-redundant storage (LRS)
4. **Advanced** tab:
   - Enable **Secure transfer required** (HTTPS only)
   - Leave other defaults
5. Click **Review + Create** → **Create**

### After Creation:
1. Go to the storage account
2. Click **Containers** under **Data storage**
3. Create two containers:
   - **Container 1**: `source-data`
   - **Container 2**: `processed-data`

### Upload Sample Data:
1. Open the sample app folder: `sample-app`
2. Run the generator script:
   ```bash
   python generate_sample_csv.py
   ```
3. Upload the generated file from `sample-app/output/sample-data.csv` to the **source-data** container
4. If you want to create the CSV manually, use this example content:
   ```
   id,name,value
   1,Product A,100
   2,Product B,200
   3,Product C,300
   ```

### Get Storage Account Key:
1. In Storage account, go to **Access keys**
2. Copy the **Connection string** for later (save to notepad)
3. You'll use this for Key Vault

---

## Task 3: Create Azure Key Vault

Key Vault stores secrets securely (e.g., storage account keys).

### Steps:
1. Search for **Key Vault** in Portal
2. Click **+ Create**
3. **Basics** tab:
   - **Resource group**: `rg-data-pipelines-dev`
   - **Key vault name**: `kv-data-pipelines-` + random suffix (e.g., `kv-data-pipelines-abc123`)
   - **Region**: Same as resource group
   - **Pricing tier**: Standard
4. **Access policy** tab:
   - Keep default (you'll manage this with Terraform later)
5. Click **Review + Create** → **Create**

### Add Secret to Key Vault:
1. Go to the Key Vault
2. Click **Secrets** in left menu
3. Click **+ Generate/Import**
4. Create secret for storage account key:
   - **Name**: `StorageAccountKey`
   - **Value**: Paste the storage account connection string from Step 2
   - Click **Create**

### Note Your Key Vault URI:
1. In Key Vault overview, copy the **Vault URI** (e.g., https://kv-data-pipelines-abc123.vault.azure.net/)
2. Save this for later

---

## Task 4: Create Azure Data Factory

Data Factory orchestrates data pipelines (ETL/ELT).

### Steps:
1. Search for **Data Factories** in Portal
2. Click **+ Create**
3. **Basics** tab:
   - **Subscription**: Your subscription
   - **Resource group**: `rg-data-pipelines-dev`
   - **Name**: `adf-data-pipelines-dev`
   - **Region**: Same as resource group
   - **Version**: V2
4. Click **Review + Create** → **Create**

### Wait for Deployment:
- This may take 2-3 minutes
- You'll see "Deployment succeeded" notification

---

## Task 5: Create ADF Linked Services

Linked Services connect ADF to data sources/sinks.

### 5a: Linked Service for Storage Account

1. Go to newly created Data Factory
2. Click **Open** or **Open in new tab** → **Launch Studio**
3. In Data Factory Studio:
   - Click **Manage** (wrench icon) in left panel
   - Click **Linked services**
   - Click **+ New**
4. Search for **Azure Blob Storage**
5. Configure:
   - **Name**: `StorageLinkedService`
   - **Authentication method**: Account key
   - **Account selection method**: From Azure subscription
   - **Storage account name**: Select `stdtpdev...` (your storage account)
   - Click **Create**

### 5b: Linked Service for Key Vault (Optional but Recommended)

1. In **Linked services**, click **+ New**
2. Search for **Azure Key Vault**
3. Configure:
   - **Name**: `KeyVaultLinkedService`
   - **Subscription**: Select yours
   - **Key vault name**: Select `kv-data-pipelines-...`
   - Click **Create**

---

## Task 6: Create ADF Datasets

Datasets define data structure for your pipelines.

### 6a: Source Dataset (Input)

1. In Data Factory Studio:
   - Click **Author** (pencil icon) in left panel
   - Click **+** → **Dataset**
2. Search for **Azure Blob Storage**
3. Configure:
   - **Name**: `SourceDataset`
   - **Linked service**: `StorageLinkedService`
   - **File path**: 
     - Container: `source-data`
     - File: Your CSV filename
   - **First row as header**: ✓ Checked
   - Click **OK**

### 6b: Sink Dataset (Output)

1. Create another dataset:
   - Click **Author** → **+** → **Dataset**
   - Search for **Azure Blob Storage**
2. Configure:
   - **Name**: `SinkDataset`
   - **Linked service**: `StorageLinkedService`
   - **File path**:
     - Container: `processed-data`
     - File: `output.csv`
   - Click **OK**

---

## Task 7: Create Copy Pipeline

A simple pipeline to copy data from source to sink.

### Steps:

1. In Data Factory Studio:
   - Click **Author** → **+** → **Pipeline**
2. Name it: `CopyDataPipeline`
3. In the **Activities** panel:
   - Search for **Copy data**
   - Drag it to the canvas
4. Configure the Copy Activity:
   - **General** tab: Name = `CopyActivity`
   - **Source** tab:
     - Source dataset: `SourceDataset`
   - **Sink** tab:
     - Sink dataset: `SinkDataset`
5. Click **Validate** (check mark icon) → should show "Pipeline validation succeeded"
6. Click **Publish all** (blue button)

---

## Task 8: Test the Pipeline

### Manual Trigger:

1. In the pipeline, click **Add trigger** → **Trigger now**
2. Click **Finish**
3. Monitor in **Monitor** tab:
   - You should see pipeline run as "Succeeded"
4. Verify output:
   - Go to Storage account
   - Check **processed-data** container
   - You should see **output.csv** file

### Congratulations! 🎉

You've successfully:
- ✅ Created Resource Group
- ✅ Created Storage Account with sample data
- ✅ Created Key Vault with secrets
- ✅ Created Data Factory
- ✅ Set up Linked Services
- ✅ Created Datasets
- ✅ Built a working Copy Pipeline

---

## Summary of Resources Created

| Resource | Name | Details |
|----------|------|---------|
| **Resource Group** | `rg-data-pipelines-dev` | Container for all resources |
| **Storage Account** | `stdtpdev*` | Blob containers: source-data, processed-data |
| **Key Vault** | `kv-data-pipelines-*` | Secret: StorageAccountKey |
| **Data Factory** | `adf-data-pipelines-dev` | Pipeline: CopyDataPipeline |

---

## Next Steps

Save these details for **Step 2: Terraform Setup**:
- Resource Group name
- Storage Account name
- Key Vault name
- Data Factory name
- Storage Account connection string (in Key Vault)

➡️ **Ready for automation?** Go to [Step 2: Terraform Setup](Step2-Terraform-Setup.md)

---

## 💡 Tips for Learning

- **Explore**: Click around in Portal to understand each service
- **Monitor**: Watch the pipeline run in real-time
- **Test**: Try uploading different data formats
- **Document**: Take screenshots for your reference
