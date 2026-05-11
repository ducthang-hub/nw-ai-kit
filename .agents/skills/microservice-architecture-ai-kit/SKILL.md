---
name: 'microservice-architecture-ai-kit'
description: 'Reference architecture guidance for product (backend/domain) .NET microservices using Clean Architecture + CQRS. Use this skill for services that own a domain, commonly persist via EF Core, and expose APIs to other services or BFFs. Trigger for questions about solution structure (Api, Application, Domain, Infrastructure, Persistence), dependency rules and architectural tests, Mediator command/query/handler patterns, NwController conventions, per-layer Add* DI registration, API versioning, FluentValidation, migrations, background consumers, and test strategy (unit/integration/architectural with AutoFixture, Moq, NetArchTest). Not for UI-facing BFF services; use ui-microservice-architecture-ai-kit for those.'
---


# MSName Microservice - AI Coding Agent Instructions

## Architecture Overview
This is a **Clean Architecture + CQRS microservice** using .NET 10, part of a larger reference architecture. The service follows strict layer separation enforced by architectural tests in `Tests.Architectural/`.
- **Api**: (`MSName.Api`): REST endpoints with versioned controllers
- **Application**(`MSName.Application`): Business logic using Mediator for CQRS (Commands/Queries)
- **Domain**(`MSName.Domain`): Core entities, no external dependencies
- **Infrastructure**(`MSName.Infrastructure`): External service integrations and cross-cutting concerns

[[if (database)]]
- **Persistence**(`MSName.Persistence`): Entity Framework Core, database context, migrations
[[endif]]

**Critical Rule**: Layer dependencies are validated by tests. Infrastructure[[if (database)]] and Persistence[[endif]] cannot reference each other or API layer.


## Solution Structure
```
MSName.sln                              # Solution file
├── 📁 Api/                           # Presentation Layer
│   ├── Program.cs                    # Application entry point
│   ├── MSName.Api.csproj              # API project file
│   ├── appsettings.json              # Configuration files
│   ├── appsettings.Development.json
│   ├── ConfigurationExtension.cs     # Configuration helpers
│   ├── ConfigureSwaggerOptions.cs    # Swagger configuration
│   ├── DependencyInjection.cs        # API service registration
│   │
│   ├── 📁 BackgroundTasks/           # Background services
│   │   ├── AssetConsumer.cs          # Asset message consumer
│   │   └── PriceConsumer.cs          # Price message consumer
│   │
│   ├── 📁 Exceptions/                # Exception handling
│   │   └── 📁 ExceptionHandlers/     # Custom exception handlers
│   │
│   ├── 📁 Filters/                   # Action filters
│   │   └── FluentValidationFilter.cs # Validation filter
│   │
│   ├── 📁 HealthCheck/               # Health check implementations
│   │   ├── AssetServiceHealthCheck.cs
│   │   └── HealthCheckServiceCollectionExtensions.cs
│   │
│   ├── 📁 Middlewares/               # Custom middleware
│   │   ├── AuthenticatedUserMiddleware.cs
│   │   └── MiddlewareExtensions.cs
│   │
│   ├── 📁 Properties/                # Launch settings
│   │   └── launchSettings.json
│   │
│   ├── 📁 Security/                  # Authentication & authorization
│   │   └── AuthenticatedUserService.cs
│   │
│   └── 📁 V1/                        # API versioning
│       └── 📁 Controllers/           # API controllers
│
├── 📁 Application/                   # Application Layer
│   ├── MSName.Application.csproj      # Application project file
│   ├── DependencyInjection.cs        # Service registration
│   ├── Topics.cs                     # Message topics configuration
│   │
│   ├── 📁 Commands/                  # CQRS Commands
│   │   └── UpdateMSNameCommand.cs     # Update price command
│   │
│   ├── 📁 Interfaces/                # Application interfaces
│   │   ├── IAssetService.cs          # Asset service contract
│   │   ├── IHealthCheckService.cs    # Health check contract
│   │   └── IMSNameDbContext.cs        # Database context contract
│   │
│   ├── 📁 Models/                    # Application DTOs
│   │   ├── AssetDto.cs               # Asset data transfer object
│   │   └── AssetPriceDto.cs          # Asset price DTO
│   │
│   ├── 📁 Queries/                   # CQRS Queries
│   │   └── GetMSNamePriceQuery.cs     # Get asset price query
│   │
│   └── 📁 Telemetry/                 # Observability
│       └── [Telemetry implementations]
│
├── 📁 Domain/                        # Domain Layer
│   ├── MSName.Domain.csproj           # Domain project file
│   └── AssetPrice.cs                 # Core domain entity
│
├── 📁 Infrastructure/                # Infrastructure Layer
│   ├── MSName.Infrastructure.csproj   # Infrastructure project file
│   ├── DependencyInjection.cs        # Service registration
│   │
│   ├── 📁 APIClients/                # External API clients
│   │
│   └── 📁 Services/                  # Infrastructure services
│
├── 📁 Persistence/                   # Data Access Layer
│   ├── MSName.Persistence.csproj      # Persistence project file
│   ├── DependencyInjection.cs        # Service registration
│   ├── PersistenceOptions.cs         # Configuration options
│   ├── MSNameDbContext.cs             # Entity Framework context
│   │
│   ├── 📁 Configurations/            # Entity configurations
│   │
│   └── 📁 Migrations/                # Database migrations│
│
├── 📁 Tests.Unit/                    # Unit Tests
│   ├── MSName.Tests.Unit.csproj       # Unit test project file
│   ├── BaseFixture.cs                # Base test fixture
│   ├── TestBase.cs                   # Test base class
│   │
│   ├── 📁 Api/                       # API layer tests
│   ├── 📁 Application/               # Application layer tests
│   ├── 📁 Infrastructure/            # Infrastructure layer tests
│   └── 📁 Persistence/               # Persistence layer tests
│
├── 📁 Tests.Integration/             # Integration Tests
│   ├── MSName.Tests.Integration.csproj # Integration test project file
│   ├── appsettings.json              # Test configuration
│   ├── DummyTest.cs                  # Sample integration test
│   ├── GlobalUsings.cs               # Global using statements
│   └── TestBase.cs                   # Integration test base
│
└── 📁 Tests.Architectural/           # Architectural Tests
    ├── MSName.Tests.Architectural.csproj # Architectural test project
    ├── ApiLayerTest.cs               # API layer architecture tests
    ├── ApplicationLayerTest.cs       # Application layer tests
    ├── DomainLayerTest.cs            # Domain layer tests
    ├── InfrastructureTest.cs         # Infrastructure layer tests
    ├── PersistenceTest.cs            # Persistence layer tests
    └── Usings.cs                     # Using statements
```


## CQRS Pattern Implementation
All business operations use Mediator with strict separation:
- **Queries**: `GetMSNameQuery`, `GetMSNamesQuery` - implement `IRequest<T>`
- **Commands**: `ProcessMSNameCommand`- same interfaces
- **Handlers**: Primary constructor injection pattern: `Handler(IService service)`
- **Notifications**: Domain events via `IPublisher` for cross-service communication

Example pattern:
```csharp
public record GetMSNameQuery(int Id) : IRequest<MSNameDto?>;
[[if (database)]]
public class GetMSNameQueryHandler(IMSNameDbContext context) : IRequestHandler<GetMSNameQuery, MSNameDto?>
[[endif]]
[[if (!database)]]
public class GetMSNameQueryHandler() : IRequestHandler<GetMSNameQuery, MSNameDto?>
[[endif]]

## Key Patterns & Conventions

### Dependency Injection
Each layer has a `DependencyInjection.cs` with `Add{Layer}` extension methods:
```csharp
// In Program.cs
builder.Services.AddApi(configuration);
builder.Services.AddApplication(configuration);
builder.Services.AddInfrastructure(configuration);
[[if (database)]]
builder.Services.AddPersistence(configuration);
[[endif]]
```

[[if (workflow)]]
### Workflow Integration
- Workflow definitions in `Application/Workflow/WorkflowDefinition.cs`
- Commands trigger workflow processes via `DraftMSNameCommand`
[[endif]]

[[if (database)]]
### Database Operations
- DbContext: `IMSNameDbContext` interface, `MSNameDbContext` implementation
- Entity configuration in `Persistence/Configurations/`
- Migrations: `dotnet ef migrations add {Name} -p .\Persistence\MSName.Persistence.csproj -s .\Api\MSName.Api.csproj`
[[endif]]

## Controller Conventions
- All controllers inherit from `NwController` (provides `[Authorize]` and `v{version:apiVersion}` routing)
- Use primary constructor injection: `MSNameController(IMediator mediator, AuthenticatedUserService auth)`
- API versioning via `[ApiVersion(1.0)]` and URL segments (`v1/msnames`)
- Process endpoints follow pattern: `/msnames/processes/{action}` for workflow operations

## Testing Strategy
- **Architectural Tests**: NetArchTest validates layer dependencies - run before structural changes
- **Unit Tests**: Use AutoFixture with `BaseFixture` customization, Moq for mocking
[[if (database)]]
- **Integration Tests**: Real database with `DatabaseFixture` and test collections
- **Test Base Classes**: `TestBase` provides common setup, `DatabaseCollection` for integration tests
[[endif]]

Test naming: `{ClassName}Test.cs` with descriptive method names like `Should_Return_MSName_When_MSNameCode_Exists`

## Development Workflow
1. **Run locally**: Use `MSName.Api` profile in `launchSettings.json` (includes Swagger at `/swagger`)
[[if (database)]]
2. **Database**: Local SQL Server with connection string in launch settings
3. **Dependencies**: Mock external services in tests; real integrations use configuration from Azure App Config
[[endif]]
[[if (!database)]]
2. **Dependencies**: Mock external services in tests; real integrations use configuration from Azure App Config
[[endif]]
[[endif]]
4. **Validation**: FluentValidation at API layer (see `MSNameDtoValidator`)

## Authentication & Security
- JWT Bearer tokens with Netwealth identity provider
- Claims: `NWUserId`, `permission`, `act` (actor), standard role claims
- `AuthenticatedUserService` populates user context via middleware
- All endpoints require authorization`

[[if (database)]]
## Entity Framework Conventions
- DbContext implements custom `IMSNameDbContext` interface
- Configuration classes in `Persistence/Configurations/`
- Migrations use SQL Server provider
- Entities use `required` properties for non-nullable references
- Primary constructor pattern in configuration classes

[[endif]]
### Local Development
```bash
# Run the service
dotnet run --project src/Api

# Run tests
dotnet test

[[if (database)]]
# Apply database migrations
dotnet ef database update -p .\Persistence\MSName.Persistence.csproj -s .\Api\MSName.Api.csproj
[[endif]]
```
### Health Checks
- Available at `/health` endpoint
[[if (database)]]
- Includes database connectivity, external service checks
[[endif]]
[[if (!database)]]
- Includes external service checks
[[endif]]
[[if (workflow)]]
- Workflow service health check via `WorkflowMsHealthCheck`
[[endif]]

## Built from

https://dev.azure.com/netwealth/Nuget-Library/_git/Netwealth.Templates.Dotnet?path=/templates/microservice/.github/copilot-instructions.md
