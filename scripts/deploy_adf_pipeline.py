#!/usr/bin/env python3
"""Deploy ADF Linked Services, Datasets, and Pipeline using REST API.

This script creates all the necessary ADF objects programmatically,
bypassing portal UI issues.
"""

from __future__ import annotations

import json
import subprocess
import sys
from typing import Any

# Configuration
RESOURCE_GROUP = "rg-data-pipelines-dev"
FACTORY_NAME = "adf-data-pipelines-dev"
STORAGE_ACCOUNT = "stdtpdev12345"
KEY_VAULT_NAME = "kv-data-pipelines-abc123"
KEY_VAULT_SECRET_NAME = "StorageAccountKey"
API_VERSION = "2018-06-01"


def run_command(cmd: str | list[str]) -> str:
    """Run a shell command and return output."""
    if isinstance(cmd, list):
        cmd = " ".join(cmd)
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        sys.exit(1)
    return result.stdout.strip()


def get_access_token() -> str:
    """Get Azure access token."""
    print("Getting access token...")
    return run_command(["az", "account", "get-access-token", "--query", "accessToken", "-o", "tsv"])


def get_subscription_id() -> str:
    """Get subscription ID."""
    return run_command(["az", "account", "show", "--query", "id", "-o", "tsv"])


def get_secret_version() -> str:
    """Get latest Key Vault secret version for storage key."""
    secret_id = run_command(
        [
            "az",
            "keyvault",
            "secret",
            "show",
            "--vault-name",
            KEY_VAULT_NAME,
            "--name",
            KEY_VAULT_SECRET_NAME,
            "--query",
            "id",
            "-o",
            "tsv",
        ]
    )
    return secret_id.rsplit("/", 1)[-1]


def deploy_resource(
    subscription_id: str,
    token: str,
    resource_path: str,
    resource_data: dict[str, Any],
    resource_type: str,
) -> None:
    """Deploy a resource to ADF."""
    url = (
        f"https://management.azure.com/subscriptions/{subscription_id}"
        f"/resourceGroups/{RESOURCE_GROUP}"
        f"/providers/Microsoft.DataFactory/factories/{FACTORY_NAME}"
        f"{resource_path}?api-version={API_VERSION}"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = json.dumps(resource_data)

    print(f"Deploying {resource_type}...")
    cmd = [
        "curl",
        "-X",
        "PUT",
        url,
        "-H",
        f"Authorization: Bearer {token}",
        "-H",
        "Content-Type: application/json",
        "-d",
        payload,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error deploying {resource_type}: {result.stderr}")
        sys.exit(1)

    response = json.loads(result.stdout)
    if "error" in response:
        print(f"Error: {response['error']['message']}")
        sys.exit(1)

    print(f"✓ {resource_type} deployed successfully")


def create_storage_linked_service(subscription_id: str, token: str) -> None:
    """Create Storage Account linked service."""
    secret_version = get_secret_version()

    linked_service = {
        "name": "StorageLinkedService",
        "properties": {
            "type": "AzureBlobStorage",
            "typeProperties": {
                "connectionString": {
                    "type": "AzureKeyVaultSecret",
                    "store": {
                        "referenceName": "KeyVaultLinkedService",
                        "type": "LinkedServiceReference",
                    },
                    "secretName": KEY_VAULT_SECRET_NAME,
                    "secretVersion": secret_version,
                },
            },
        },
    }

    deploy_resource(
        subscription_id,
        token,
        "/linkedservices/StorageLinkedService",
        linked_service,
        "Storage Linked Service",
    )


def create_keyvault_linked_service(subscription_id: str, token: str) -> None:
    """Create Key Vault linked service."""
    linked_service = {
        "name": "KeyVaultLinkedService",
        "properties": {
            "type": "AzureKeyVault",
            "typeProperties": {
                "baseUrl": f"https://{KEY_VAULT_NAME}.vault.azure.net/",
            },
        },
    }

    deploy_resource(
        subscription_id,
        token,
        "/linkedservices/KeyVaultLinkedService",
        linked_service,
        "Key Vault Linked Service",
    )


def create_source_dataset(subscription_id: str, token: str) -> None:
    """Create source dataset."""
    dataset = {
        "name": "SourceDataset",
        "properties": {
            "linkedServiceName": {
                "referenceName": "StorageLinkedService",
                "type": "LinkedServiceReference",
            },
            "type": "DelimitedText",
            "typeProperties": {
                "location": {
                    "type": "AzureBlobStorageLocation",
                    "container": "source-data",
                    "fileName": "sample-data.csv",
                },
                "columnDelimiter": ",",
                "escapeChar": "\\",
                "firstRowAsHeader": True,
                "quoteChar": '"',
            },
        },
    }

    deploy_resource(
        subscription_id,
        token,
        "/datasets/SourceDataset",
        dataset,
        "Source Dataset",
    )


def create_sink_dataset(subscription_id: str, token: str) -> None:
    """Create sink dataset."""
    dataset = {
        "name": "SinkDataset",
        "properties": {
            "linkedServiceName": {
                "referenceName": "StorageLinkedService",
                "type": "LinkedServiceReference",
            },
            "type": "DelimitedText",
            "typeProperties": {
                "location": {
                    "type": "AzureBlobStorageLocation",
                    "container": "processed-data",
                    "fileName": "output.csv",
                },
                "columnDelimiter": ",",
                "escapeChar": "\\",
                "firstRowAsHeader": True,
                "quoteChar": '"',
            },
        },
    }

    deploy_resource(
        subscription_id,
        token,
        "/datasets/SinkDataset",
        dataset,
        "Sink Dataset",
    )


def create_pipeline(subscription_id: str, token: str) -> None:
    """Create copy pipeline."""
    pipeline = {
        "name": "CopyDataPipeline",
        "properties": {
            "activities": [
                {
                    "name": "CopyActivity",
                    "type": "Copy",
                    "dependsOn": [],
                    "policy": {
                        "timeout": "7.00:00:00",
                        "retry": 0,
                        "retryIntervalInSeconds": 30,
                        "secureOutput": False,
                        "secureInput": False,
                    },
                    "userProperties": [],
                    "typeProperties": {
                        "source": {
                            "type": "DelimitedTextSource",
                            "storeSettings": {
                                "type": "AzureBlobStorageReadSettings",
                                "recursive": True,
                                "enablePartitionDiscovery": False,
                            },
                            "formatSettings": {
                                "type": "DelimitedTextReadSettings",
                            },
                        },
                        "sink": {
                            "type": "DelimitedTextSink",
                            "storeSettings": {
                                "type": "AzureBlobStorageWriteSettings",
                            },
                            "formatSettings": {
                                "type": "DelimitedTextWriteSettings",
                                "quoteAllText": True,
                                "fileExtension": ".csv",
                            },
                        },
                        "enableStaging": False,
                    },
                    "inputs": [
                        {
                            "referenceName": "SourceDataset",
                            "type": "DatasetReference",
                        }
                    ],
                    "outputs": [
                        {
                            "referenceName": "SinkDataset",
                            "type": "DatasetReference",
                        }
                    ],
                }
            ],
            "annotations": [],
        },
    }

    deploy_resource(
        subscription_id,
        token,
        "/pipelines/CopyDataPipeline",
        pipeline,
        "Copy Pipeline",
    )


def trigger_pipeline(subscription_id: str, token: str) -> str:
    """Trigger the pipeline run."""
    url = (
        f"https://management.azure.com/subscriptions/{subscription_id}"
        f"/resourceGroups/{RESOURCE_GROUP}"
        f"/providers/Microsoft.DataFactory/factories/{FACTORY_NAME}"
        f"/pipelines/CopyDataPipeline/createRun?api-version={API_VERSION}"
    )

    print("\nTriggering pipeline run...")
    cmd = [
        "curl",
        "-X",
        "POST",
        url,
        "-H",
        f"Authorization: Bearer {token}",
        "-H",
        "Content-Type: application/json",
        "-d",
        "{}",
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error triggering pipeline: {result.stderr}")
        sys.exit(1)

    response = json.loads(result.stdout)
    if "error" in response:
        print(f"Error: {response['error']['message']}")
        sys.exit(1)

    run_id = response.get("runId")
    print(f"✓ Pipeline triggered successfully")
    print(f"  Run ID: {run_id}")
    return run_id


def main() -> None:
    """Main function."""
    print("===========================================")
    print("ADF Pipeline Deployment Script")
    print("===========================================\n")

    # Get credentials
    subscription_id = get_subscription_id()
    token = get_access_token()

    print(f"Subscription ID: {subscription_id}")
    print(f"Resource Group: {RESOURCE_GROUP}")
    print(f"Factory: {FACTORY_NAME}\n")

    # Deploy resources
    print("Step 1: Creating Linked Services...")
    create_keyvault_linked_service(subscription_id, token)
    create_storage_linked_service(subscription_id, token)

    print("\nStep 2: Creating Datasets...")
    create_source_dataset(subscription_id, token)
    create_sink_dataset(subscription_id, token)

    print("\nStep 3: Creating Pipeline...")
    create_pipeline(subscription_id, token)

    print("\nStep 4: Triggering Pipeline Run...")
    run_id = trigger_pipeline(subscription_id, token)

    print("\n===========================================")
    print("✓ All resources deployed successfully!")
    print("===========================================")
    print(f"\nPipeline Run ID: {run_id}")
    print("\nTo check the pipeline status:")
    print(f"  az datafactory pipeline-run query-by-factory --factory-name {FACTORY_NAME} "
          f"--resource-group {RESOURCE_GROUP}")


if __name__ == "__main__":
    main()
