---
name: 'fusioncache-caching-ai-kit'
description: 'FusionCache implementation patterns and best practices for .NET applications using Redis-backed distributed caching. Use this skill whenever the user asks about FusionCache, ZiggyCreatures.FusionCache, distributed caching, in-memory caching, L1 cache, L2 cache, Redis backplane, RedisCache, RedisCacheOptions, FusionCacheNewtonsoftJsonSerializer, or cache synchronisation across instances. Also trigger when the user asks how to add caching to a .NET microservice, configure Azure Redis Cache, set cache entry duration, use a cache-aside pattern, prevent cache stampede, register FusionCache in Program.cs, or choose between in-memory-only and Redis-backed caching strategies.'
---


# FusionCache - Distributed Caching with Redis

## Introduction

FusionCache is a powerful and versatile caching library for .NET applications that provides seamless management of both in-memory (L1) and distributed (L2) caches. It offers a hybrid caching solution combining speed, reliability, and scalability.

## Compatibility

Supported from:
- .NET 5+
- .NET Standard 2.0+
- .NET Core 2.0+
- .NET Framework 4.6.1+

**For .NET 10.0 projects:** Ensure `Microsoft.Extensions.Caching.Memory` >= 10.0.0 is installed.

**For .NET 8.0 projects:** Ensure `Microsoft.Extensions.Caching.Memory` >= 9.0.0 is installed.

## Implementation Options

### Option 1: In-Memory Cache Only

For simple scenarios without distributed cache requirements.

**Install package:**
```shell
dotnet add package ZiggyCreatures.FusionCache
```

**Register service:**
```csharp
builder.Services.AddFusionCache();
```

### Option 2: Redis with Backplane (Recommended)

Redis provides excellent distributed storage with speed, scalability, and versatility. The Backplane enables efficient synchronization across distributed systems.

**Install packages:**
```shell
dotnet add package ZiggyCreatures.FusionCache
dotnet add package ZiggyCreatures.FusionCache.Serialization.NewtonsoftJson
dotnet add package Microsoft.Extensions.Caching.StackExchangeRedis
dotnet add package ZiggyCreatures.FusionCache.Backplane.StackExchangeRedis
```

**Configuration:**

Add to `appsettings.json`:

```json
{
  "RedisCacheOptions": {
    "InstanceName": "MyMicroservice|",
    "Configuration": "redis-aue-npdsi-shared-01.redis.cache.windows.net:6380,password=xxx,ssl=true,abortConnect=False"
  }
}
```

| Key | Description |
|-----|-------------|
| `InstanceName` | Prefix for all cache entries. Use microservice name with suffix `\|` |
| `Configuration` | Connection string for Azure Redis instance |

**Register service:**

```csharp
private static void AddFusionCache(this IServiceCollection services, IConfiguration configuration)
{
    services.AddOptions<RedisCacheOptions>()
            .Bind(configuration.GetSection("RedisCacheOptions"));
            
    services.AddFusionCache()
        .WithSerializer(new FusionCacheNewtonsoftJsonSerializer())
        .WithDistributedCache(serviceProvider =>
        {
            var redisCacheOptions = serviceProvider
                .GetRequiredService<IOptions<RedisCacheOptions>>().Value;
            return new RedisCache(redisCacheOptions);
        })
        .WithBackplane(serviceProvider =>
        {
            var redisCacheOptions = serviceProvider
                .GetRequiredService<IOptions<RedisCacheOptions>>().Value;
            return new RedisBackplane(new RedisBackplaneOptions 
            { 
                Configuration = redisCacheOptions.Configuration 
            });
        });
}
```

## Usage in Code

Inject `IFusionCache` into your services or controllers:

```csharp
public class GetAssetsPriceWithRating(
    IAssetApiClient assetApiClient,
    IPriceApiClient priceApiClient,
    IRatingApiClient ratingApiClient,
    IFusionCache cache) : NwController
{
    [HttpGet("assets/price-ratings", Name = nameof(GetAssetsPriceWithRating))]
    [Produces("application/json")]
    [ProducesResponseType(typeof(List<AssetPriceRatingDto>), 200)]
    public async Task<IActionResult> GetAssetsPriceRatings(
        CancellationToken cancellationToken)
    {
        var assetPriceRating = new List<AssetPriceRatingDto>();
        var resultAssets = await assetApiClient.GetAssetsAsync();
        
        foreach (var asset in resultAssets)
        {
            var result = await cache.GetOrSetAsync(
                $"Asset_{asset.AssetCode}", 
                async _ =>
                {
                    var resultPrice = await priceApiClient
                        .GetAssetPriceAsync(asset.AssetCode);
                    var resultRating = await ratingApiClient
                        .GetRatingByCodeAsync(asset.AssetCode);
                        
                    return new AssetPriceRatingDto(
                        AssetCode: asset.AssetCode,
                        AssetDescription: asset.AssetDescription,
                        Price: resultPrice?.Content?.Price ?? 0,
                        Rating: resultRating?.Content?.Value ?? 0,
                        RatingRecommendation: resultRating?.Content?.Recommendation ?? string.Empty
                    );
                }, 
                TimeSpan.FromMinutes(15), 
                cancellationToken
            );

            assetPriceRating.Add(result);
        }
        
        return Ok(assetPriceRating);
    }
}
```

## Multiple Redis Instances

While a single Redis instance per microservice is preferred, some scenarios require sharing cache data across microservices, necessitating access to multiple Redis instances.

**Configuration:**

```json
{
  "RedisCacheOptions": {
    "InstanceName": "AssetUI|",
    "Configuration": "redis-aue-npdsi-shared-01.redis.cache.windows.net:6380,password=xxx,ssl=true,abortConnect=False"
  },
  "SharedRedisCacheOptions": {
    "InstanceName": "Shared|",
    "Configuration": "redis-aue-npdsi-shared-01.redis.cache.windows.net:6380,password=xxx,ssl=true,abortConnect=False"
  }
}
```

**Register services:**

```csharp
private static void AddFusionCache(this IServiceCollection services, IConfiguration configuration)
{
    // Default microservice cache instance
    services.AddOptions<RedisCacheOptions>()
            .Bind(configuration.GetSection("RedisCacheOptions"));

    services.AddFusionCache()
        .WithSerializer(new FusionCacheNewtonsoftJsonSerializer())
        .WithDistributedCache(serviceProvider =>
        {
            var redisCacheOptions = serviceProvider
                .GetRequiredService<IOptions<RedisCacheOptions>>().Value;
            return new RedisCache(redisCacheOptions);
        })
        .WithBackplane(serviceProvider =>
        {
            var redisCacheOptions = serviceProvider
                .GetRequiredService<IOptions<RedisCacheOptions>>().Value;
            return new RedisBackplane(new RedisBackplaneOptions 
            { 
                Configuration = redisCacheOptions.Configuration 
            });
        });

    // Shared cache instance
    var sharedCachingOption = configuration
        .GetSection("SharedRedisCacheOptions")
        .Get<RedisCacheOptions>();

    services.AddFusionCache("Shared")
        .WithSerializer(new FusionCacheNewtonsoftJsonSerializer())
        .WithDistributedCache(serviceProvider =>
        {
            return new RedisCache(sharedCachingOption);
        })
        .WithBackplane(serviceProvider =>
        {
            return new RedisBackplane(new RedisBackplaneOptions 
            { 
                Configuration = sharedCachingOption.Configuration 
            });
        });
}
```

**Usage with multiple instances:**

```csharp
public class MyController : Controller
{
    private readonly IFusionCache _defaultCache;
    private readonly IFusionCache _sharedCache;

    public MyController(IFusionCache defaultCache, IFusionCacheProvider cacheProvider)
    {
        _defaultCache = defaultCache;
        _sharedCache = cacheProvider.GetCache("Shared");
    }
}
```

## Limitations

- **MaximumPayloadBytes:** Default 1 MB. Entries larger than this won't be saved and attempts will be logged
  - **Recommendation:** Keep payload size at 200KB or less for optimal Redis performance
- **MaximumKeyLength:** Default 1024 characters. Attempts to store values exceeding this are logged and not stored

## Best Practices

1. **Use appropriate cache keys** - Include microservice prefix to avoid collisions
2. **Set reasonable expiration times** - Balance freshness with performance
3. **Keep payloads small** - Aim for ≤200KB for best Redis performance
4. **Use serialization** - Always configure JSON serialization for complex types
5. **Handle cache misses gracefully** - Provide fallback logic
6. **Monitor cache performance** - Track hit rates and payload sizes
7. **Use named caches for separation** - When sharing across microservices

## References

- [FusionCache Gentle Introduction](https://github.com/ZiggyCreatures/FusionCache/blob/main/docs/AGentleIntroduction.md)
- [Named Caches Documentation](https://github.com/ZiggyCreatures/FusionCache/blob/main/docs/NamedCaches.md)
- [Backplane Documentation](https://github.com/ZiggyCreatures/FusionCache/blob/main/docs/Backplane.md)
- [Microsoft Caching Overview](https://learn.microsoft.com/en-us/aspnet/core/performance/caching/overview?view=aspnetcore-9.0#hybridcache)

## Built from

https://netwealth.atlassian.net/wiki/spaces/BS/pages/908591291/FusionCache