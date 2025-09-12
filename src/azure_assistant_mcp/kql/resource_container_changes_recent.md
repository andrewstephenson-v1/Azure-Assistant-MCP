# Recent subscription/resource group changes (30d)

```kql
resourcecontainerchanges
| extend operationTime = todatetime(properties.changeAttributes.timestamp)
| where operationTime >= ago(30d)
| project operationTime, properties.changeType, properties.changeAttributes.operation, properties.targetResourceId
| order by operationTime desc
```

