# Advisor recommendations

```kql
advisorresources
| extend category=tostring(properties.category), impact=tostring(properties.impact), problem=tostring(properties.shortDescription.problem)
| project name, category, impact, problem, resourceId
| order by category asc
```

