---
name: 'cancellation-tokens-ai-kit'
description: 'Cancellation Token Implementation Guidelines for .NET Applications. Use this skill whenever the user asks about cancellation tokens, async cancellation, request cancellation, OperationCanceledException, CancellationTokenSource, task cancellation, aborting async operations, HttpContext.RequestAborted, IsCancellationRequested, ThrowIfCancellationRequested, or propagating cancellation through service/repository layers in .NET. Also trigger when the user asks how to cancel HTTP requests, long-running loops, background services, or EF Core queries.'
---


# Cancellation Token Guidelines

## What is a Cancellation Token?

A `CancellationToken` is a struct used to signal that an operation should be cancelled. It's commonly used in asynchronous programming to cancel tasks, HTTP requests, or any long-running operations.

## Important Warning

**Cancellation Tokens cancel processing** - Be careful not to terminate a process halfway through if you are updating data and it would leave it in a bad state.

## Using Cancellation Tokens in .NET Web Apps

### Pass the Token from HTTP Request

.NET Core automatically provides a `CancellationToken` via the `HttpContext.RequestAborted` property. This ensures that if the client disconnects, the operation is cancelled.

```csharp
public async Task<IActionResult> GetData(CancellationToken cancellationToken)
{
    var data = await _dataService.FetchDataAsync(cancellationToken);
    return Ok(data);
}
```

### Propagate the Token to Dependencies

Always pass the token down to services, repositories, or any async methods:

```csharp
public async Task<List<Item>> FetchDataAsync(CancellationToken cancellationToken)
{
    return await _dbContext.Items
        .Where(x => x.IsActive)
        .ToListAsync(cancellationToken);
}
```

### For Long Running Loops - Check for Cancellation Explicitly

#### Option 1: Check IsCancellationRequested
```csharp
while (!cancellationToken.IsCancellationRequested)
{
    try
    {
        await DoWorkAsync(cancellationToken);
    }
    catch (OperationCanceledException ex) when (ex.CancellationToken == cancellationToken)
    {
        logger.LogInformation(ex, "The application is terminating.");
        break;
    }
}
```

#### Option 2: ThrowIfCancellationRequested
```csharp
foreach (var item in data)
{
    cancellationToken.ThrowIfCancellationRequested(); 
    // Processing logic here
}
```

### Use with Task.Delay or Task.Run

```csharp
await Task.Delay(5000, cancellationToken);
```

### Avoid Swallowing Cancellation Exceptions

Always let `OperationCanceledException` bubble up unless you have a good reason to catch it:

```csharp
try
{
    await SomeOperationAsync(cancellationToken);
}
catch (OperationCanceledException)
{
    _logger.LogInformation("Operation was canceled.");
    // Re-throw or handle appropriately
}
```

### Use CancellationTokenSource for Manual Cancellation

If you need to cancel based on custom logic:

```csharp
var cts = new CancellationTokenSource();
cts.CancelAfter(TimeSpan.FromSeconds(10)); // auto-cancel after 10s
await SomeOperationAsync(cts.Token);
```

## Using Cancellation Tokens in WCF

### Current Limitations

While introducing asynchronous APIs alongside existing WCF services is a step forward, it does not fully address the core limitations of our current WCF implementation:

- Many components across service, business, and data layers remain synchronous
- Lack support for `CancellationToken`
- Restricts ability to implement true request cancellation and scalability

### Recommendation

If your objective is to modernise and future proof the platform, we strongly recommend **migrating these functionalities into dedicated microservices** rather than retrofitting asynchronous support into the existing WCF stack.

### WCF Limitations

By default, WCF does **not support passing** `CancellationToken` as a parameter in `[OperationContract]` methods:

- WCF does not propagate cancellation from client to server
- If a client disconnects or times out, the server continues processing unless explicitly handled
- `CancellationToken` parameters in service contracts will cause serialization issues
- Most business logic is synchronous and doesn't accept cancellation tokens
- Cancellation tokens are not passed into downstream code, so cannot actually interrupt operations

### Introducing Async Support via .NET Core Web API

To modernise service architecture and enable asynchronous operations, introduce **Core Web API** endpoints alongside existing WCF services.

**Important**: .NET 8+ allows running **CoreWCF (SOAP)** and **Core Web API (REST)** side-by-side within the same project. This hybrid approach offers a strategic migration path that enables:

- Gradual transition from SOAP to REST
- Backward compatibility with legacy systems  
- Incremental refactoring and modernisation of service implementations

#### Implementation Steps

1. **Add ASP.NET Core Web API Support**
```csharp
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
```

2. **Map Controllers and Enable Swagger**
```csharp
app.UseSwagger();
app.UseSwaggerUI();
app.MapControllers();
```

3. **Convert WCF Service to Controller**

The Service, Business, and Data layers must be updated to support asynchronous operations and accept cancellation tokens:

```csharp
[ApiController]
[Route("api/[controller]")]
public class FundController(IFundService fundService) : ControllerBase
{
    [HttpGet("by-asset")]
    public async Task<ActionResult<Fund>> GetFundByAssetAsync(
        [FromQuery] string assetCode,
        [FromQuery] string invokerUsername,
        CancellationToken cancellationToken)
    {
        var fund = await fundService.FundsRetrieveByAssetAsync(
            assetCode, 
            invokerUsername, 
            cancellationToken);
            
        if (fund == null) return NotFound();
        return Ok(fund);
    }
}
```

## Best Practices

1. **Always pass cancellation tokens** - Include `CancellationToken` parameter in all async methods
2. **Use HttpContext.RequestAborted** - Leverage built-in cancellation for web requests
3. **Propagate through layers** - Pass tokens from controllers to services to repositories
4. **Check cancellation in loops** - Use `ThrowIfCancellationRequested()` in long-running loops
5. **Don't swallow cancellation** - Let `OperationCanceledException` bubble up appropriately
6. **Consider data consistency** - Ensure cancellation doesn't leave data in inconsistent state
7. **Test cancellation scenarios** - Verify proper cleanup when operations are cancelled
8. **Use timeouts judiciously** - Combine with timeouts for robust cancellation behavior

## Integration with Entity Framework

```csharp
public async Task<User> GetUserAsync(int userId, CancellationToken cancellationToken)
{
    return await _context.Users
        .FirstOrDefaultAsync(u => u.Id == userId, cancellationToken);
}

public async Task<List<Order>> GetOrdersAsync(int userId, CancellationToken cancellationToken)
{
    return await _context.Orders
        .Where(o => o.UserId == userId)
        .ToListAsync(cancellationToken);
}
```

## Integration with HttpClient

```csharp
public async Task<ApiResponse> CallExternalApiAsync(
    string endpoint, 
    CancellationToken cancellationToken)
{
    using var response = await _httpClient.GetAsync(endpoint, cancellationToken);
    var content = await response.Content.ReadAsStringAsync(cancellationToken);
    return JsonSerializer.Deserialize<ApiResponse>(content);
}
```

## Built from

https://netwealth.atlassian.net/wiki/spaces/BS/pages/1073316756/Cancellation+Tokens