# Service/Resource health advisories

```kql
healthresources
| extend status=tostring(properties.status), title=tostring(properties.title), level=tostring(properties.level), lastUpdate=todatetime(properties.lastUpdateTime)
| project title, status, level, lastUpdate, subscriptionId
| order by lastUpdate desc
```

