# Generic resource listing

```kql
resources
| project name, type, location, resourceGroup, subscriptionId
| order by name asc
| limit 50
```

