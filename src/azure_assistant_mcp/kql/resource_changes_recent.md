# Recent resource changes (7d)

```kql
resourcechanges
| extend operationTime = todatetime(properties.changeAttributes.timestamp)
| where operationTime >= ago(7d)
| project operationTime, properties.changeType, properties.changeAttributes.operation, properties.targetResourceId
| order by operationTime desc
```

