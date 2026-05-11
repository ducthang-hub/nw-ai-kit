---
name: 'logging-standards-ai-kit'
description: 'Logging Standards and Best Practices for .NET Applications covering structured logging, log levels, PII protection, Serilog, and exception handling. Use this skill whenever the user asks about logging in .NET, ILogger usage, structured logging vs string interpolation, choosing the right log level (Trace, Debug, Information, Warning, Error, Critical), PII or sensitive data in logs, masking client details, Datadog logging, Serilog configuration, LogContext enrichment, BeginScope, log scopes, rethrow with throw vs throw ex, custom exceptions, or serialising objects safely with {@Object}. Also trigger when the user asks which data can or cannot appear in logs, how to avoid log noise or high cost in production, performance implications of over-logging, or how to attach properties like account number or transaction ID to all logs within a scope.'
---


# Logging Standards

## General Principles

When logging, make sure your logs are useful. Think about what problem you are trying to troubleshoot and what kind of information would be useful. Too many logs just make noise and obscure issues, but you also do not want to end up with no information on how to resolve issues.

**Look at your logs regularly** - are you getting a lot of warnings or errors that don't actually matter? Are you seeing errors without any useful information on them?

## PII and Sensitive Information

### Data that CAN be logged (visible and searchable in Datadog)
- Netwealth Account Number
- Netwealth Client ID  
- Adviser user name
- Model Manager user name
- Fund Manager user name
- NW Admin user name
- IP Address

### Data (PII) that CANNOT be logged and CANNOT be in Datadog
- Client user name
- Client's first name, last name and date of birth
- Client's contact details
- TFN
- Professional Third Party user name

### PII Masking Examples
PII should be masked in logs or not logged at all. Use masking techniques to protect sensitive data while maintaining log usefulness.

**Important**: API requests are captured in APM tooling, so special care must be taken to not expose sensitive information in URLs or request parameters.

## Structured Logging

### Always use structured logs over string concatenation

When logging, always use structured logs over string concatenation/interpolation. This marks the fields as properties on the logs, which can then be searched in APM tools.

```csharp
string accountNumber = "WRAP012345";
string asset = "BHP";
DateTime processingDate = new DateTime(2021, 01, 01);
Portfolio portfolio = new Portfolio(100, 20, 5);

// DO THIS - but if object has sensitive information do not log object 
// Account, Asset and Date are all available for searching in APM tools
_logger.LogInformation("The account {Account} does not own asset {Asset} on {Date:o}. {@Value}", 
    accountNumber, asset, processingDate, portfolio);

// NOT THIS
// This is equivalent to the above in the message, but does not have extra fields
_logger.LogInformation($"The Account {accountNumber} does not own asset {asset} on {processingDate:o}. {JsonConvert.SerializeObject(portfolio)}");
```

### Object Serialization Warning
Take care when using the `{@Object}` structured logging format to not serialize objects with potentially sensitive data. If in doubt, explicitly select the object properties to log instead of serializing the entire object.

## Log Levels

Always log to a relevant log level to ensure important logs are easily discoverable and can be disabled/enabled using configuration.

| Level | Description | Usage Guidelines |
|-------|-------------|------------------|
| **Trace** | Most detailed messages, may contain sensitive app data | Disabled by default, **not** for production |
| **Debug** | For debugging and development | Use with caution in production due to high volume |
| **Information** | Tracks general flow of the app, may have long-term value | Use cautiously to avoid high costs and noise |
| **Warning** | Abnormal or unexpected events that don't cause app failure | For handled errors and conditions |
| **Error** | Errors and exceptions that cannot be handled | Indicates failure in current operation or request |
| **Critical** | Failures requiring immediate attention | Examples: data loss, out of disk space |

### Performance Impact
Over-logging has performance and cost impact only when logs are enabled. If your log level is disabled, it will not have significant performance or cost impacts.

## Log Scopes and Contexts

### Using Log Scopes
Attach information to all logs within a scope to make finding logs easier:

```csharp
ILogger<MyClass> _logger;

public void MyMethod(Trans trans)
{
    // DO THIS
    using (_logger.BeginScope(new Dictionary<string, object>
    {
        ["TransId"] = trans.TransId,
    }))
    {
        MyPreProcess(); // This will have TransId in scope
    }

    // This log message is outside the scope, so will not have the properties
    _logger.LogInformation("Finished");
}

private void MyPreProcess()
{
    // This log message will have all the properties specified on the scope attached
    // eg in app insights, customDimensions.Scope["TransId"]
    _logger.LogInformation("Preprocessing started");
}
```

### Using Serilog LogContext
For large volume of logs (e.g., adding process id), use LogContext enrichment:

```csharp
// At startup, configure LogContext enrichment
builder.Services.AddSerilog((sp, cfg) => cfg
        .Enrich.FromLogContext()
        .Enrich.WithProperty("MyGlobalProperty", "MyGlobalPropertyValue")
        // ...

public class MyClass
{
    private ILogger<MyClass> _logger;
    
    public void MyMethod(string accountNumber)
    {
        using (LogContext.PushProperty("AccountNumber", accountNumber))
        {
            // This log and any nested logs will have the custom properties
            // eg in app insights, customDimensions.AccountNumber
            _logger.LogInformation("Running MyMethod");
        }
    }
}
```

## Exception Handling

### Never manually rethrow exceptions
After catching an exception, never rethrow using `throw ex;`, always use `throw;` to preserve stack trace:

```csharp
// DO THIS - preserves stack trace
catch (Exception ex)
{
    throw;
}

// NOT THIS - loses stack trace
catch (Exception ex)
{
    throw ex;
}
```

### Throw specific exceptions
Avoid throwing `new Exception()`. Use specific exceptions or create custom ones:

```csharp
public void SearchForFile(string accountNumber)
{
    // Throw custom exception for specific handling
    if (accountNumber.Length != 10) 
        throw new InvalidAccountException("Invalid Account", accountNumber);

    string filePath = $@"C:/temp/{accountNumber}.json";

    // Throw appropriate standard exception
    if (!File.Exists(filePath)) 
        throw new FileNotFoundException("Could not find account file in temp directory", filePath);

    return File.ReadAllText(filePath);
}
```

### Custom Exception Example
```csharp
[Serializable]
public class InvalidAccountException : Exception
{
    public InvalidAccountException() : base() { }
    public InvalidAccountException(string? message) : base(message) { }
    public InvalidAccountException(string? message, Exception? innerException) : base(message, innerException) { }
    public InvalidAccountException(string? message, string accountNumber) : base(message) 
    { 
        AccountNumber = accountNumber;
    }

    public string? AccountNumber { get; set; }

    public override string ToString()
    {
        string s = GetType().ToString() + ": " + Message;

        if (!string.IsNullOrEmpty(AccountNumber))
            s += $"{Environment.NewLine}Account Number: {AccountNumber}";

        if (InnerException != null)
            s += Environment.NewLine + " ---> " + InnerException.ToString();

        if (StackTrace != null)
            s += Environment.NewLine + StackTrace;

        return s;
    }

    protected InvalidAccountException(SerializationInfo info, StreamingContext context) : base(info, context) { }
}
```

### Bubble up exceptions with context
**Don't log PII when adding context!**

Log exceptions only once - where they are eventually handled. Add context by wrapping with new exceptions:

```csharp
public class MyController : Controller
{
    private ILogger _logger;

    public IActionResult MyEndpoint()
    {
        try
        {
            var result = MyMethodThatFails("1x");
            return Ok(result);
        }
        catch (Exception ex)
        {
            // Log only at the handling point
            _logger.LogError(ex, "Processing MyEndpoint failed");
            return StatusCode(500);
        }
    }

    // DO THIS - add context and preserve original exception
    private int MyMethodThatFails(string input)
    {
        try
        {
            return int.Parse(input);
        }
        catch(Exception ex)
        {
            // Don't log here, just add context and wrap
            throw new Exception($"Failed for input {input}", ex);
        }
    }
}
```

### API Error Responses
When an API fails, return appropriate non-2xx status codes:

```csharp
[HttpPost]
[Route("{username}", Name = "AddUser")]
[ProducesResponseType(typeof(UserDto), StatusCodes.Status201Created)]
[ProducesResponseType(StatusCodes.Status400BadRequest)]
[ProducesResponseType(StatusCodes.Status409Conflict)]
public async Task<IActionResult> Add(string username)
{
    if (!ModelState.IsValid)
        return BadRequest(ModelState);

    try
    {
        await _mediator.Send(new AddUser.Command(username));
    }
    catch (ConflictException ex)
    {
        _logger.LogInformation(ex, "Encountered conflict while adding user: {Username}", username);
        return Conflict();
    }
    catch (ArgumentException ex)
    {
        _logger.LogInformation(ex, "Invalid username: {Username}", username);
        return BadRequest();
    }

    var user = await _mediator.Send(new GetUser.Query(username));
    string uri = Url.Link("GetUser", new { username });
    return Created(uri, user);
}
```

### Don't swallow exceptions
Let exceptions bubble up unless you explicitly need to handle them. Returning empty/null/default objects hides failures from consumers:

```csharp
// DO THIS - let exceptions bubble up
public string GoodSample()
{
    try
    {
        return MyFailingMethod();
    }
    catch (Exception ex)
    {
        // Add context and rethrow
        throw;
    } 
}

// NOT THIS - swallows exceptions
public string BadSample()
{
    try
    {
        return MyFailingMethod();
    }
    catch (Exception ex)
    {
        // Client won't know it failed!
        return ""; 
    }
}
```

## Configuration

### Log startup errors to console
Use Serilog BootstrapLogger for startup error logging:

```csharp
using Serilog;

Log.Logger = new LoggerConfiguration()
    .Enrich.FromLogContext()
    .WriteTo.Console()
    .CreateBootstrapLogger();

try
{
    var builder = WebApplication.CreateBuilder(args);
    builder.Host.UseSerilog((ctx, services, cfg) => cfg
            .ReadFrom.Configuration(ctx.Configuration)
            .ReadFrom.Services(services)
            .Enrich.FromLogContext()
            .WriteTo.Console(),
        preserveStaticLogger: true);
        
    // Services and app setup...

    app.Run();
}
catch (Exception e)
{
    Log.Fatal(e, "An exception occurred triggering a fatal error");
    throw;
}
```

### Configure minimum log levels via configuration

#### Default Microsoft Logging (`appsettings.json`)
```json
{
    "Logging": {
        "LogLevel": {
            "Default": "Information",
            "Azure": "Warning",
            "Microsoft": "Warning",
            "Microsoft.Hosting": "Information"
        },
        "Console": {
            "LogLevel": {
                "Default": "Information",
                "Microsoft.Hosting": "Trace"
            }
        },
        "ApplicationInsights": {
            "LogLevel": {
                "Default": "Information"
            }
        }
    }
}
```

#### Serilog Configuration (`appsettings.json`)
```json
{
  "Serilog": {
    "MinimumLevel": {
      "Default": "Information",
      "Override": {
        "Azure": "Warning",
        "Microsoft": "Warning",
        "Microsoft.Hosting": "Information",
        "System": "Warning",
        "Netwealth.AspNetCore.ServiceModel.LoggingInspector": "Warning"
      }
    }
  }
}
```

## Best Practices Summary

1. **Use structured logging** - Enable searchable log properties
2. **Protect PII** - Never log sensitive personal information
3. **Choose appropriate log levels** - Match severity to content
4. **Add context with scopes** - Make logs easier to correlate
5. **Handle exceptions properly** - Preserve stack traces and add context
6. **Configure via settings** - Enable runtime log level changes
7. **Monitor log quality** - Regular review for noise and usefulness

## Built from

https://netwealth.atlassian.net/wiki/spaces/BS/pages/52613810