---
name: 'dotnet-resiliency-ai-kit'
description: '.NET resiliency patterns using Microsoft.Extensions.Http.Resilience and Polly, covering retry, circuit breaker, timeout, and rate limiting for HttpClient and Refit clients. Use this skill whenever the user asks about resiliency, fault tolerance, transient error handling, retry policies, exponential backoff, jitter, circuit breakers, rate limiting, AddStandardResilienceHandler, AddResilienceHandler, HttpCircuitBreakerStrategyOptions, HttpTimeoutStrategyOptions, or RateLimiterStrategyOptions. Also trigger when the user asks how to make HTTP calls more reliable, prevent cascading failures, handle 503 or 429 responses, configure timeouts for upstream services, or add Polly to an HttpClient or Refit client in .NET.'
---


# .NET Resiliency Guidelines

## Introduction

Resilience is crucial for maintaining reliable and responsive APIs. `Microsoft.Extensions.Http.Resilience`, introduced in .NET 8 and continued in .NET 10, abstracts Polly's resilience features, allowing us to easily implement resilience strategies.

## Implementation

### Install Package
```bash
dotnet add package Microsoft.Extensions.Http.Resilience
```

### Configure HttpClient or RefitClient

Use the recommended `AddStandardResilienceHandler` extension on the `IHttpClientBuilder`, this adds a resilience handler with a **standard resilience pipeline** suitable for most scenarios.

```csharp
var services = new ServiceCollection();

services.AddHttpClient("my-client")
        .AddStandardResilienceHandler(options =>
        {
            // Configure standard resilience options here
        });
```

## Standard Resilience Pipeline

The standard pipeline implements the following strategies in order:

| **Order** | **Strategy** | **Description** |
|-----------|--------------|-----------------|
| **1** | Rate limiter | Limits the maximum number of concurrent requests being sent to the dependency |
| **2** | Total request timeout | Applies an overall timeout to the execution, ensuring that the request, including retry attempts, doesn't exceed the configured limit |
| **3** | Retry | Retries the request in case the dependency is slow or returns a transient error |
| **4** | Circuit breaker | Blocks the execution if too many direct failures or timeouts are detected |
| **5** | Attempt timeout | Limits each request attempt duration and throws if it's exceeded |

### Configuration Example

```csharp
services.AddRefitClient<IAssetApiClient>()
    .ConfigureHttpClient((sp, client) => client.BaseAddress = GetUpstreamMsUrl(configuration, "AssetServiceAddress"))
    .AddStandardResilienceHandler(o =>
        {
            // 1. Rate limiter
            o.RateLimiter.DefaultRateLimiterOptions.PermitLimit = 1000; // Default value is 1000
            o.RateLimiter.DefaultRateLimiterOptions.QueueLimit = 0; // Default value is 0

            // 2. Total request timeout
            o.TotalRequestTimeout.Timeout = TimeSpan.FromSeconds(30); // Default value is 30 seconds

            // 3. Retry
            o.Retry.Delay = TimeSpan.FromSeconds(2); // Default value is 2 seconds
            o.Retry.MaxRetryAttempts = 3; // Default value is 3 attempts
            o.Retry.BackoffType = DelayBackoffType.Exponential; // Default value is DelayBackoffType.Exponential (2s, 4s, 8s)
            o.Retry.UseJitter = true; // Default value is true

            // 4. Circuit breaker
            o.CircuitBreaker.FailureRatio = 0.1; // Default value is 0.1 (10%)
            o.CircuitBreaker.SamplingDuration = TimeSpan.FromSeconds(30); // Default value is 30 seconds, this needs to be at least double attempt timeout

            // 5. Attempt timeout
            o.AttemptTimeout.Timeout = TimeSpan.FromSeconds(10); // Default value is 10 seconds
        });
```

### Selective Strategy Application

Sometimes, it might be appropriate to not apply the resilience strategy universally. For example, below is only apply Retry strategy in response to specific scenarios like a 503 error:

```csharp
// ...
.AddStandardResilienceHandler(options =>
{
    options.Retry.ShouldHandle = new PredicateBuilder<HttpResponseMessage>()
        .HandleResult(response => response.StatusCode == HttpStatusCode.ServiceUnavailable);
});
```

### Custom Pipeline Configuration

There are scenarios where the standard resilience pipeline might not be suitable. For example, implementing a retry strategy may sometimes be inadvisable due to potential side effects like duplicate processing or increased system load:

```csharp
// ...
.AddResilienceHandler("custom-pipeline", builder =>
{
    builder
        .AddRateLimiter(new RateLimiterStrategyOptions())
        .AddTimeout(new HttpTimeoutStrategyOptions())
        .AddCircuitBreaker(new HttpCircuitBreakerStrategyOptions());
})
```

## Best Practices

1. **Understand your dependencies** - Configure timeouts and retry policies based on downstream service characteristics
2. **Avoid cascading failures** - Use circuit breakers to prevent overwhelming failing services
3. **Monitor resilience metrics** - Track success rates, failure rates, and circuit breaker states
4. **Test failure scenarios** - Regularly test resilience patterns in controlled environments
5. **Consider side effects** - Be cautious with retry policies for non-idempotent operations

## References

- [Building Resilient Cloud Services with .NET 8+](https://devblogs.microsoft.com/dotnet/building-resilient-cloud-services-with-dotnet-8/)
- [Polly Documentation](https://www.pollydocs.org/strategies/index.html)

## Built from

https://netwealth.atlassian.net/wiki/spaces/BS/pages/513638561/.NET+Resiliency