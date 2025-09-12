# Resource groups without tags

```kql
resourcecontainers
| where type =~ 'microsoft.resources/subscriptions/resourcegroups'
| where isnull(tags) or bag_length(tags) == 0
| project name, subscriptionId, location
| order by name asc
```

