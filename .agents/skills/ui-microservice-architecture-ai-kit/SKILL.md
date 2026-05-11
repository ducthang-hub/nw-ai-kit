---
name: 'ui-microservice-architecture-ai-kit'
description: 'Architecture guide for UI-facing BFF .NET microservices: thin orchestration between frontend and product services. Applies to BFFs using Refit clients, Netwealth.Workflow for create/edit/delete flows, FusionCache with Redis, JWT/Kong auth, and optional Kafka background consumers. Trigger for BFF design and review topics: single-purpose controller action files, API client wiring, workflow vs direct-read API call decisions, NwController conventions, Add* DI extension patterns, versioned controllers, AuthenticatedUserService, IWorkflowClient, IEncryptor, and FluentValidation. Not for product/domain services that own domain models or databases; use microservice-architecture-ai-kit for those.'
---


# MSName UI Microservice - AI Coding Agent Instructions

## Project Architecture
This is a .NET 10 Web API microservice that handles workflows and  UI interactions.
**Microservice Gateway**: This microservice communicating with other microservices via Refit clients
**Workflow Engine**: Leverages `Netwealth.Workflow` for business process management with permission-based action filtering
**Caching**: Uses FusionCache with Redis for distributed caching and backplane messaging
**Security**: JWT-based authentication with Kong gateway integration and Azure App Configuration for secrets

## Web Application Structure

```
MSNameUI/
├── Api/                                # Main Web API project
│   ├── Program.cs                      # Entry point with middleware pipeline
│   ├── DependencyInjection.cs         # Service registration hub
│   ├── V1/Controllers/                 # Versioned API endpoints
│   │   ├── NwController.cs            # Base controller (auth + versioning)
│   │   ├── WorkflowsController.cs     # Workflow operations
│   │   ├── GetAssets.cs               # Single-purpose endpoint files
│   │   ├── GetAssetById.cs            # Single-purpose endpoint files
│   │   └── CreateAssetsDraft.cs       # Single-purpose endpoint files
│   ├── APIClients/                    # External service integrations
│   │   ├── AssetMicroservice/         # Asset service Refit clients
│   │   ├── PriceMicroservice/         # Price service clients
│   │   └── RatingMicroservice/        # Rating service clients
│   ├── BackgroundTasks/               # Kafka consumers & background services
│   ├── Security/                      # AuthenticatedUserService & auth logic
│   ├── Workflow/                      # WorkflowService & permission filtering
│   ├── Models/                        # DTOs and data models
│   ├── Validators/                    # FluentValidation rules
│   └── Middlewares/                   # Custom middleware (auth context)
├── Tests.Unit/                        # Unit tests with AutoFixture/Moq
└── Test.Integration/                  # Integration tests with live services
```

### Key Structural Patterns
- **Single-Purpose Controllers**: Each API action must be placed in its own file within `src/Api/V1/Controllers/`. Do not group multiple actions in a single controller file; use one file per action.
example: `GetPrice.cs`, `GetLatestPrice.cs`, `GetPrices.cs`
- **Refit API Clients**: For each backend microservice, create a dedicated file inside `src/Api/ApiClients/`. All Refit endpoints for a microservice should be defined in its corresponding client file.
- **Validators**: Implement FluentValidation rules in `src/Api/Validators/`.
- **Extension Method DI**: All service registration uses `services.Add{ServiceName}()` pattern
- **Background Services**: Kafka consumers for event-driven processing
- **Middleware Pipeline**: Custom authentication middleware populates `AuthenticatedUserService`

### 1. Workflow Integration (Create/Edit/Delete Operations)
- **When**: For operations that modify data (Create, Edit, Delete)
- **Why**: These operations require approval workflows, audit trails, and business process management
- **How**: Use `IWorkflowClient` to initiate or manage workflow instances

### 2. Direct API Calls (Read Operations)
- **When**: For operations that only read data (Get, Query, Search)
- **Why**: Read operations don't require workflow approval and should be fast and direct
- **How**: Use injected API clients or services to call microservices directly

## Implementation Examples
### Workflow-Based Controller Example (Create/Edit/Delete)

```csharp
[ApiVersion(1.0)]
public class CreateAssetDraftController(
    IWorkflowClient workflowClient, 
    AuthenticatedUserService authenticatedUserService, 
    IEncryptor encryptor) : NwController
{
    [HttpPost("assets/workflows/create")]  
    [Consumes("application/json")]
    [Produces("application/json")]
    [ProducesResponseType(typeof(string), 200)]
    [Tags("Asset")]
    public async Task<IActionResult> CreateAssetDraft(
        [FromBody][Validate] AssetDto asset, 
        CancellationToken cancellationToken)
    {
        // Create workflow instance for approval process
        var response = await workflowClient.CreateWorkflowInstance(
            "CreateAsset", // Workflow definition key
            JsonConvert.SerializeObject(asset),
            authenticatedUserService.Username,
            authenticatedUserService.Username,
            null);

        response.EnsureSuccessStatusCode();

        // Return encrypted workflow ID
        return Ok(encryptor.EncryptStringEncoded(response.Data));
    }
}
```


### Direct API Controller Example (Read Operations)

```csharp
[ApiVersion(1.0)]
public class AssetQueryController(
    IAssetApiClient assetApiClient,
    IPriceApiClient priceApiClient,
    IRatingApiClient ratingApiClient) : NwController
{
    [HttpGet("assets/{assetCode}")]
    [Produces("application/json")]
    [ProducesResponseType(typeof(AssetDto), 200)]
    [ProducesResponseType(404)]
    [Tags("Asset")]
    [KongPermission(Permission.AssetMaintenanceAsset)]
    [KongUserType(UserType.NetwealthAdmin)]
    public async Task<IActionResult> GetAssetByCode(
        string assetCode, 
        CancellationToken cancellationToken)
    {
        // Direct API call to microservice
        var result = await assetApiClient.GetAssetAsync(assetCode, cancellationToken);
        
        return result == null
            ? NotFound()
            : Ok(new AssetDto(
                AssetCode: result.AssetCode, 
                AssetDescription: result.AssetDescription));
    }

    [HttpGet("assets")]
    [Produces("application/json")]
    [ProducesResponseType(typeof(IEnumerable<AssetPriceRatingDto>), 200)]
    [Tags("Asset")]
    [KongPermission(Permission.AssetMaintenanceAsset)]
    [KongUserType(UserType.NetwealthAdmin)]
    public async Task<IActionResult> GetAssetsWithPriceAndRating(
        CancellationToken cancellationToken)
    {
        // Multiple direct API calls for read operations
        var assetsTask = assetApiClient.GetAssetsAsync(cancellationToken);
        var pricesTask = priceApiClient.GetPricesAsync(cancellationToken);
        var ratingsTask = ratingApiClient.GetRatingsAsync(cancellationToken);

        await Task.WhenAll(assetsTask, pricesTask, ratingsTask);

        var assets = await assetsTask;
        var prices = await pricesTask;
        var ratings = await ratingsTask;

        // Combine data from multiple microservices
        var result = assets.Select(asset => new AssetPriceRatingDto
        {
            Asset = new AssetDto(asset.AssetCode, asset.AssetDescription),
            Price = prices.FirstOrDefault(p => p.AssetCode == asset.AssetCode),
            Rating = ratings.FirstOrDefault(r => r.AssetCode == asset.AssetCode)
        });

        return Ok(result);
    }
}
```


### Local Development
```bash
# Run the web application
dotnet run --project src/Api

# Run tests
dotnet test

# Watch for changes during development
dotnet watch run --project src/Api
```

### Health Checks
- Available at `/health` endpoint
- Includes external service dependencies


## Testing Strategy
- **Tests.Unit**: Component logic and service testing
- **Tests.Integration**: End-to-end application integration tests

## Common Gotchas
- Background services are disabled in staging (`IsStaging()` extension)
- Refit clients require explicit error handling (`EnsureSuccessStatusCode()`)
- All external service URLs must be configured in `Infrastructure:Microservice` section in launchSettings.json

## Built from

https://dev.azure.com/netwealth/Nuget-Library/_git/Netwealth.Templates.Dotnet?path=/templates/uiMicroservice/.github/copilot-instructions.md