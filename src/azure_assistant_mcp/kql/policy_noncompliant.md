# Non-compliant policy resources

```kql
policyresources
| extend complianceState=tostring(properties.complianceState)
| where complianceState =~ 'NonCompliant'
| project policyAssignmentName=tostring(properties.policyAssignmentName), policyDefinitionName=tostring(properties.policyDefinitionName), complianceState, resourceId
```

