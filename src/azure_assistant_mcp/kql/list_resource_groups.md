# List resource groups

```kql
resourcecontainers
| where type =~ 'microsoft.resources/subscriptions/resourcegroups'
| project name, subscriptionId, location
| order by name asc
| limit 50
```

