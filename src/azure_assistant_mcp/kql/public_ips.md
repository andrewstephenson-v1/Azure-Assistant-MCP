# Public IP addresses

```kql
resources
| where type =~ 'microsoft.network/publicipaddresses'
| project name, resourceGroup, location, subscriptionId, properties.ipAddress
```

