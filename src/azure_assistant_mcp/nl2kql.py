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

    # Subscriptions list
    if ("subscription" in q) and ("list" in q or "all" in q or "show" in q):
        meta["intent"] = "list_subscriptions"
        kql = (
            "resourcecontainers\n"
            "| where type =~ 'microsoft.resources/subscriptions'\n"
            "| project name, subscriptionId\n"
            "| order by name asc"
        )
        return kql, meta

    # Resource groups without tags
    if ("resource group" in q or "resource groups" in q) and ("without tag" in q or "no tag" in q or "untagged" in q):
        meta["intent"] = "untagged_resource_groups"
        kql = (
            "resourcecontainers\n"
            "| where type =~ 'microsoft.resources/subscriptions/resourcegroups'\n"
            "| where isnull(tags) or bag_length(tags) == 0\n"
            "| project name, subscriptionId, location\n"
            "| order by name asc"
        )
        return kql, meta

    # Generic resource group listing
    if ("resource group" in q or "resource groups" in q) and ("list" in q or "show" in q or "all" in q or "any" in q or "find" in q):
        meta["intent"] = "list_resource_groups"
        kql = (
            "resourcecontainers\n"
            "| where type =~ 'microsoft.resources/subscriptions/resourcegroups'\n"
            "| project name, subscriptionId, location\n"
            "| order by name asc\n"
            "| limit 50"
        )
        return kql, meta

    # Advisor recommendations
    if ("advisor" in q or "recommendation" in q):
        meta["intent"] = "advisor_recommendations"
        kql = (
            "advisorresources\n"
            "| extend category=tostring(properties.category), impact=tostring(properties.impact), problem=tostring(properties.shortDescription.problem)\n"
            "| project name, category, impact, problem, resourceId\n"
            "| order by category asc"
        )
        return kql, meta

    # Policy non-compliance
    if ("policy" in q) and ("non-compliant" in q or "noncompliant" in q or "non compliant" in q or "compliance" in q):
        meta["intent"] = "policy_non_compliance"
        kql = (
            "policyresources\n"
            "| extend complianceState=tostring(properties.complianceState)\n"
            "| where complianceState =~ 'NonCompliant'\n"
            "| project policyAssignmentName=tostring(properties.policyAssignmentName), policyDefinitionName=tostring(properties.policyDefinitionName), complianceState, resourceId\n"
        )
        return kql, meta

    # Health incidents/advisories
    if ("health" in q or "incident" in q or "advisories" in q or "advisory" in q):
        meta["intent"] = "service_health"
        kql = (
            "healthresources\n"
            "| extend status=tostring(properties.status), title=tostring(properties.title), level=tostring(properties.level), lastUpdate=todatetime(properties.lastUpdateTime)\n"
            "| project title, status, level, lastUpdate, subscriptionId\n"
            "| order by lastUpdate desc"
        )
        return kql, meta

    # Manual changes last 30 days (resourcechanges)
    if ("manual" in q and "change" in q) and ("30" in q or "30d" in q or "last 30" in q or "month" in q):
        meta["intent"] = "manual_changes_30d"
        kql = (
            "resourcechanges\n"
            "| extend operationTime = todatetime(properties.changeAttributes.timestamp)\n"
            "| where operationTime > ago(30d)\n"
            "| extend changedBy = tostring(properties.changeAttributes.changedBy)\n"
            "| extend operation = tostring(properties.changeAttributes.operation)\n"
            "| extend resourceId = tostring(properties.targetResourceId)\n"
            "| extend resourceGroup = tolower(extract('/resourceGroups/([^/]+)/', 1, resourceId))\n"
            "// Optional: restrict to specific resource groups\n"
            "// | where resourceGroup in~ ('rg-a','rg-b')\n"
            "| where operation !in ('Microsoft.Compute/virtualMachines/restart/action', 'Microsoft.Compute/virtualMachines/start/action', 'Microsoft.Compute/virtualMachines/deallocate/action')\n"
            "| where changedBy contains '@'\n"
            "| project operationTime, resourceId, properties.targetResourceType, properties.changeType, resourceGroup, changedBy, operation\n"
            "| order by operationTime desc"
        )
        return kql, meta

    # Recent changes (resource level)
    if ("change" in q or "changed" in q or "changes" in q) and not ("resource group" in q):
        meta["intent"] = "resource_changes_recent"
        kql = (
            "resourcechanges\n"
            "| extend operationTime = todatetime(properties.changeAttributes.timestamp)\n"
            "| where operationTime > ago(30d)\n"
            "| project operationTime, changeType, operationName, targetResourceId\n"
            "| order by changeTime desc\n"
        )
        return kql, meta

    # Recent changes (resource group / subscription level)
    if ("change" in q or "changed" in q or "changes" in q) and ("resource group" in q or "subscription" in q):
        meta["intent"] = "resource_container_changes_recent"
        kql = (
            "resourcecontainerchanges\n"
            "| extend operationTime = todatetime(properties.changeAttributes.timestamp)\n"
            "| where operationTime > ago(30d)\n"
            "| project operationTime, changeType, operationName, targetResourceId\n"
            "| order by changeTime desc\n"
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
