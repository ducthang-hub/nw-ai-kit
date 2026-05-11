---
name: 'health-checks-ai-kit'
description: 'Health check implementation standards for .NET microservices, covering required endpoints and tagging conventions. Use this skill whenever the user asks about health checks, liveness probes, readiness probes, /health endpoints, /health/live, /health/ready, AddHealthChecks, HealthCheckResult, HealthCheckOptions, or health check tags such as liveness, dependency, infra, external-service, or internal-service. Also trigger when the user asks how to monitor a microservice, configure Azure Web App health check monitoring, integrate health checks with a load balancer, check SQL Server, Redis, or Azure Service Bus connectivity, or expose a health endpoint for a deployment pipeline readiness check.'
---


# Health Check Standards

A microservice must expose 2 or 3 health checks, depending on the requirements in the app.

## Required Endpoints

### `/health` (Required)
- **Purpose**: Generic check to validate the application is running properly and can communicate with dependencies
- **Usage**: Monitored by support microservice and Azure Web App health check monitoring
- **Response Time**: May be slower to respond due to dependency checks
- **Azure Integration**: Should be monitored by Azure Web App health check to automatically restart instances

### `/health/live` (Required)  
- **Purpose**: Simple 200 response to validate service can be reached
- **Usage**: Called by deployment pipeline and downstream services
- **Response Time**: Must be very fast with minimal logic
- **Load Balancer**: Used by load balancer unless `/health/ready` is configured

### `/health/ready` (Optional)
- **Purpose**: Shows application is running and ready to receive requests
- **Usage**: For services with long startup times
- **Load Balancer**: Should be used by load balancer when present

## Health Check Tags

Use tag filtering to execute specific subsets of checks:

| **Endpoint** | **Included tags** | **Tag meaning** |
|--------------|-------------------|-----------------|
| `/health/live` | `liveness` | Self check - ensures the service process is running |
| `/health` | No filters, all tags | All health checks |
| `/health/ready` | `dependency` `infra` | Infrastructure dependencies (SQL, Redis, Kafka, etc.) |
| | `dependency` `external-service` | Third-party service dependencies |
| | `dependency` `internal-service` | Netwealth internal microservice dependencies |

## Dependency Health Check Guidelines

### Internal Netwealth Service Dependencies
- **Recommended tags**: `dependency` `internal-service`
- **Endpoint**: Use `/health/live` endpoint for basic liveness checks
- **Request**: If service doesn't provide `/health/live`, request the owner team to implement it

### Special Services

#### WCF Services
- Starting from version `1.5.0`, `Netwealth.AspNetCore.ServiceModel` NuGet automatically configures WCF health checks
- Use `AddWcfServices` to register the connection
- **Do not** call `GetHealth` SOAP endpoints

#### Workflow
- Starting from version `2.2.0`, `Netwealth.Workflow` NuGet includes liveness health checks
- From version `5.0.0`, automatically configures workflow health checks with `AddWorkflowClient`

#### AIS DoJob
- Call the base route with a GET request to check connection

### External Service (3rd Party) Dependencies
- **Recommended tags**: `dependency` `external-service`
- **Implementation**: Use service-specific lightweight API call
- **Performance**: Verify availability without impacting performance

### Infrastructure Dependencies
- **Recommended tags**: `dependency` `infra`
- **Components**: SQL Database, Azure Service Bus, Azure Redis Cache, etc.
- **Recommendation**: Use [AspNetCore.Diagnostics.HealthChecks](https://github.com/Xabaril/AspNetCore.Diagnostics.HealthChecks) NuGet packages

## Implementation Example

```csharp
public void ConfigureServices(IServiceCollection services)
{
    services.AddHealthChecks()
        .AddCheck("self", () => HealthCheckResult.Healthy(), tags: new[] { "liveness" })
        .AddSqlServer(connectionString, tags: new[] { "dependency", "infra" })
        .AddCheck<ExternalApiHealthCheck>("external-api", tags: new[] { "dependency", "external-service" })
        .AddCheck<InternalServiceHealthCheck>("internal-service", tags: new[] { "dependency", "internal-service" });
}

public void Configure(IApplicationBuilder app)
{
    app.UseHealthChecks("/health/live", new HealthCheckOptions
    {
        Predicate = check => check.Tags.Contains("liveness")
    });
    
    app.UseHealthChecks("/health/ready", new HealthCheckOptions
    {
        Predicate = check => check.Tags.Contains("dependency")
    });
    
    app.UseHealthChecks("/health");
}
```

## Azure App Service Configuration

Configure Azure App Service to monitor the `/health` endpoint for automatic instance restarts. Use these Terraform modules for default support:

- `terraform-azurerm-nwl-function-app-windows` (stable or >= v11.2.4)
- `terraform-azurerm-nwl-function-app-linux` (stable or >= v9.3.2)
- `terraform-azurerm-nwl-web-app-windows` (stable or >= v5.3.1)
- `terraform-azurerm-nwl-web-app-linux` (stable or >= v4.2.2)

If not using these modules, manually set `health_check_path` to `/health`.

## Deployment Health Checks

### Post-Deployment Staging Slot
- **Primary**: Use `/health/ready` for reliable readiness checks
- **Fallback**: Use `/health/live` if `/health/ready` is not available
- **UDP Configuration**: Configure via `backendAppHealthRoute`, `backendAppNoDbHealthRoute`, or `frontendBlazorAppHealthRoute`

### Internal Service Dependencies
- **Recommendation**: Exclude `internal-service` tag from readiness checks
- **Reason**: Multiple parallel deployments might cause readiness failures and block production swaps
- **Exception**: Include only if fully aware of potential deployment conflicts

## Monitoring Integration

### Netwealth Support App
Follow [integration guidelines](https://netwealth.atlassian.net/wiki/x/_QAuEw) to integrate health checks.

### Datadog
Follow [Datadog integration guidelines](https://netwealth.atlassian.net/wiki/spaces/BS/pages/958300406) for health check monitoring.

### Azure Metrics
Azure App Services provide health check metrics with instance-specific information.

## Best Practices

1. **Keep checks lightweight** - Only check 1 layer deep for dependencies
2. **Fail fast** - Return appropriate status codes quickly
3. **Avoid information leakage** - Don't expose sensitive information in health responses
4. **Monitor regularly** - Set up alerting for health check failures
5. **Test failure scenarios** - Ensure health checks accurately reflect service state

## Built from

https://netwealth.atlassian.net/wiki/spaces/BS/pages/183961041