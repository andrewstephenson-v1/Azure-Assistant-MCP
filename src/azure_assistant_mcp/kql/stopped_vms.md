# Stopped or deallocated virtual machines

```kql
resources
| where type =~ 'microsoft.compute/virtualmachines'
| extend powerState = tostring(properties.extended.instanceView.powerState.displayStatus)
| where powerState has_any ('stopped', 'deallocated')
| project name, resourceGroup, location, subscriptionId, powerState
| order by name asc
```

