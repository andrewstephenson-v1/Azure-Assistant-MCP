# List subscriptions

```kql
resourcecontainers
| where type =~ 'microsoft.resources/subscriptions'
| project name, subscriptionId
| order by name asc
```

