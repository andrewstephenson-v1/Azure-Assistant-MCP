# Key Vault network posture

```kql
resources
| where type =~ 'microsoft.keyvault/vaults'
| extend firewallDefaultAction = tostring(properties.networkAcls.defaultAction)
| project name, resourceGroup, location, subscriptionId, firewallDefaultAction
| order by name asc
```

