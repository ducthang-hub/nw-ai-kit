---
name: 'feature-management-ai-kit'
description: 'Feature flag and feature management standards using DevCycle for Netwealth .NET applications. Use this skill whenever the user asks about feature flags, feature toggles, feature switches, DevCycle, IDevCycleClientAccessor, IsEnabledAsync, GetValueAsync, GetVariableAsync, Netwealth.FeatureManagement NuGet, feature variable naming conventions, targeting rules, All Users rules, JSON variable schemas, permanent flags, cleaning up flags, or configuring DevCycle SDK keys. Also trigger when the user asks how to enable or disable functionality at runtime, roll out features gradually, configure feature flags for different environments, or use feature flags in .NET services or controllers.'
---


# Feature Management Standards with DevCycle

## TL;DR: Quick Standards

* **When done with a flag, remove the flag from your code completely**
* **When using a permanent flag, ensure the default in code is sensible**
* **Global naming standard:** Use dashes (`-`) within name segments, use dot (`.`) between name segments
    * Example: `name-segment-1.name-segment-2`
* **Feature naming standard:** `[microservice / domain].[context]`
    * Example: `portfolio.adviser-dashboard`
    * Example: `trading.execution`
* **Feature tags:** Nation, Tribe and Team
* **Variable naming standard:** `[feature-name].[variable]`
    * Example: `portfolio.adviser-dashboard.returns-widget-enabled`
    * Example: `trading.execution.netting-enabled`
* **Keys:** Use the default value
* **Variables:**
    * JSON variables should always use a schema
    * Number and String variables should use a schema where possible
* **Targeting Rules:**
    * Set an All Users rule as the last rule to handle default cases
    * Try to ensure the All Users rule matches the code

## Using DevCycle in .NET

### 1. Installation

Add the `Netwealth.FeatureManagement` NuGet package to your project:

```shell
dotnet add package Netwealth.FeatureManagement
```

### 2. Configuration

Add your DevCycle Server SDK key to your `appsettings.json`:

```json
{
  "DevCycle": {
    "ServerKey": "your-devcycle-server-sdk-key"
  }
}
```

**For deployments:** DevCycle SDK keys are included in Bedrock Shared Key Vaults (e.g., `kv-aue-{env}-shared-nwl`). Reference the `devcycle-netwealth-platform-server-sdk-secret` secret in your terraform.

**For Windows WebApps:** Either change to Linux WebApp or specify `use_32_bit_worker = false` for proper SDK functionality.

**For local development:** Use the Sandbox key.

### 3. Register Services

In your `Program.cs`:

```csharp
using Netwealth.FeatureManagement;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddFeatureManagement();

var app = builder.Build();
```

### 4. Using Feature Flags

Inject `IDevCycleClientAccessor` into your service or controller. Four methods available:

1. **`Task<bool> IsEnabledAsync`** - Returns boolean values only
2. **`Task<T> GetValueAsync<T>`** - Returns any value type
3. **`Task<Variable<T>> GetVariableAsync<T>`** - Returns DevCycle Variable with evaluation reason
4. **`Task<IDevCycleClient> GetClientAsync`** - Full access to underlying client

#### Basic Usage Example

```csharp
public class MyService(IDevCycleClientAccessor devCycleAccessor)
{
    public async Task<bool> IsFeatureEnabledAsync(
        string variableKey, 
        string username, 
        CancellationToken cancellationToken = default)
    {
        return await devCycleAccessor.IsEnabledAsync(
            username,
            variableKey,
            defaultValue: false,
            cancellationToken
        );
    }
}
```

#### Advanced Usage with Custom User Context

```csharp
public class MyService(IDevCycleClientAccessor devCycleAccessor)
{
    public async Task<bool> IsFeatureEnabledAsync(
        string variableKey, 
        object userContext, 
        CancellationToken cancellationToken = default)
    {
        var user = new DevCycleUser(
            userId: userContext.UserId, 
            customData: new Dictionary<string, object> 
            { 
                { "dealerCode", userContext.DealerCode }
            }
        );
      
        return await devCycleAccessor.IsEnabledAsync(
            user,
            variableKey,
            defaultValue: false,
            cancellationToken
        );
    }
}
```

#### JSON Variables

For JSON Variables, use `JObject` from Newtonsoft.Json:

```csharp
public record MyVarType(string Test);

// Usage
var myVariableJObject = await devCycleClientAccessor.GetVariableAsync(
    user, 
    "my-variable-key", 
    new JObject { { "Test", "123" } }, 
    cancellationToken
);
var myVariable = myVariableJObject.Value.ToObject<MyVarType>();
```

## DevCycle Concepts

### Glossary

* **Variables:** Feature flags grouped inside Features. Variables have states defined in Configurations
* **Features:** Groupings of Variables that manage Configurations and Targeting Rules
* **Configurations:** Sets the states for variables within a Feature
* **Targeting Rules:** Conditions determining which Configuration to apply

### Feature Management

* Features should reflect a Domain or Microservice boundary
* Variables within a feature might need to change together
* Mark Status as 'Complete' when finished to serve one variation for all users
* **Always remove the code when done with the feature flag**

### Variables

* Use Variable Schemas for all variables (Enum, Regex, or JSON)
* JSON variables must always use a JSON schema
* Access additional settings in the Variables view

### Targeting Rules

* Use information passed from the code
* Each environment can have its own rules
* Create a default 'All Users' rule for default configuration
* Ensure the All Users rule matches the code default

### Tagging

Use tags to identify:
1. Current owning platform/tribe/nation
2. Team ownership

### Approval Workflow

* Changes to Variables, Variations, or Targeting Rules require approval
* Reviews done by Product Owners or Product Managers
* No other changes allowed during review

## Data Storage Requirements

* **Confidentiality level:** Internal (General) - one level above "Public"
* **Criticality:** Low
* **Integrity:** Low

**Audits:** Quarterly reviews will identify old/unused data or data exceeding requirements for deletion/migration.

## Best Practices

1. **Remove flags when done** - Don't leave dead feature flags in code
2. **Use sensible defaults** - Permanent flags should have safe default values
3. **Apply schemas** - Validate configuration with schemas
4. **Use proper naming** - Follow the established naming conventions
5. **Tag appropriately** - Ensure features are tagged with team/tribe/nation
6. **Document targeting rules** - Make rules clear and match code defaults
7. **Clean up regularly** - Participate in quarterly audits

## Built from

- https://netwealth.atlassian.net/wiki/spaces/BS/pages/1127088234/Feature+Management+Standards+with+DevCycle
- https://netwealth.atlassian.net/wiki/spaces/BS/pages/1444642869/How+to+Use+DevCycle+in+.NET+Netwealth.FeatureManagement