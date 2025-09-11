from typing import Dict, Tuple
import re


def generate_kql(question: str) -> Tuple[str, Dict[str, str]]:
    """Very simple heuristic NL -> KQL generator.

    Returns (kql_query, metadata) where metadata includes 'intent'.
    """
    q = question.strip().lower()
    meta: Dict[str, str] = {"intent": "generic"}

    # Common VM queries
    if ("vm" in q or "virtual machine" in q) and ("stopped" in q or "deallocated" in q):
        meta["intent"] = "stopped_vms"
        kql = (
            "resources\n"
            "| where type =~ 'microsoft.compute/virtualmachines'\n"
            "| extend powerState = tostring(properties.extended.instanceView.powerState.displayStatus)\n"
            "| where powerState has_any ('stopped', 'deallocated')\n"
            "| project name, resourceGroup, location, subscriptionId, powerState\n"
            "| order by name asc"
        )
        return kql, meta

    if ("public ip" in q or "internet" in q) and ("exposed" in q or "open" in q):
        meta["intent"] = "public_ips"
        kql = (
            "resources\n"
            "| where type =~ 'microsoft.network/publicipaddresses'\n"
            "| project name, resourceGroup, location, subscriptionId, properties.ipAddress"
        )
        return kql, meta

    if ("storage" in q and ("unencrypted" in q or "not encrypted" in q)):
        meta["intent"] = "unencrypted_storage"
        kql = (
            "resources\n"
            "| where type =~ 'microsoft.storage/storageaccounts'\n"
            "| extend isEncrypted = tostring(properties.encryption.services.blob.enabled)\n"
            "| where isEncrypted != 'true'\n"
            "| project name, resourceGroup, location, subscriptionId, isEncrypted"
        )
        return kql, meta

    if ("keyvault" in q or "key vault" in q) and ("firewall" in q or "public" in q):
        meta["intent"] = "keyvault_network"
        kql = (
            "resources\n"
            "| where type =~ 'microsoft.keyvault/vaults'\n"
            "| extend firewallDefaultAction = tostring(properties.networkAcls.defaultAction)\n"
            "| project name, resourceGroup, location, subscriptionId, firewallDefaultAction\n"
            "| order by name asc"
        )
        return kql, meta

    # Default generic listing
    kql = (
        "resources\n"
        "| project name, type, location, resourceGroup, subscriptionId\n"
        "| order by name asc\n"
        "| limit 50"
    )
    return kql, meta
