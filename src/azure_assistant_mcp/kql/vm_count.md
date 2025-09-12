# VM count across scope

```kql
resources
| where type =~ 'microsoft.compute/virtualmachines'
| summarize VMCount = count()
```

