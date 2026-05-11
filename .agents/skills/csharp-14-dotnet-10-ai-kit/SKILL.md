---
name: 'csharp-14-dotnet-10-ai-kit'
description: 'C# 14 and .NET 10 language guidance (also covering C# 13), for the November 2025 release. Use this skill whenever the user asks about C# 14 features such as extension members, extension blocks, null-conditional assignment, field-backed properties using the field keyword, partial constructors, partial events, user-defined compound assignment operators, or nameof for unbound generics. Also trigger for C# 13 features including params collections, the new Lock type, ref struct interfaces, allows ref struct constraints, partial properties, overload resolution priority, or implicit index access in object initialisers. Apply when the repo targets .NET 10 or when the .NET version is unspecified (default to .NET 10 + C# 14 unless locked to an earlier version).'
---

# C# 14 syntax

## Release
- Release date: November 2025

## What's new in C# 14
- Extension members via `extension` blocks for instance and static extension members
- Null-conditional assignment using `?.` and `?[]` on the left-hand side
- `nameof` support for unbound generic types like `List<>`
- More implicit conversions between `Span<T>`, `ReadOnlySpan<T>`, and arrays
- Modifiers on simple lambda parameters (e.g. `ref`, `in`, `out`) without explicit types
- `field`-backed properties using the `field` contextual keyword
- Partial instance constructors and partial events
- User-defined compound assignment operators and increment/decrement operators

## What's new in C# 13
- `params` collections
- New `Lock` type and `lock` semantics
- New escape sequence `\e`
- Method group natural type improvements
- Implicit index access in object initialisers
- `ref` locals and `unsafe` in iterators and `async` methods
- `ref struct` types can implement interfaces
- `allows ref struct` in generic constraints
- Partial properties and indexers in `partial` types
- Overload resolution priority attribute

## Examples

### C# 14: Extension members
```csharp
public static class Enumerable
{
	extension<TSource>(IEnumerable<TSource> source)
	{
		public bool IsEmpty => !source.Any();
		public IEnumerable<TSource> Where(Func<TSource, bool> predicate) { /* ... */ }
	}
}
```

### C# 14: `field`-backed property
```csharp
public string Message
{
	get;
	set => field = value ?? throw new ArgumentNullException(nameof(value));
}
```

### C# 14: Null-conditional assignment
```csharp
customer?.Order = GetCurrentOrder();
```

### C# 13: `params` collections
```csharp
public void Concat<T>(params ReadOnlySpan<T> items)
{
	for (int i = 0; i < items.Length; i++)
	{
		Console.Write(items[i]);
		Console.Write(" ");
	}
	Console.WriteLine();
}
```

### C# 13: Implicit index access in object initialisers
```csharp
public class TimerRemaining
{
	public int[] buffer { get; set; } = new int[10];
}

var countdown = new TimerRemaining()
{
	buffer =
	{
		[^1] = 0,
		[^2] = 1,
		[^3] = 2,
		[^4] = 3,
		[^5] = 4,
		[^6] = 5,
		[^7] = 6,
		[^8] = 7,
		[^9] = 8,
		[^10] = 9
	}
};
```

### C# 13: Partial property
```csharp
public partial class C
{
	public partial string Name { get; set; }
}

public partial class C
{
	private string _name;
	public partial string Name
	{
		get => _name;
		set => _name = value;
	}
}
```

### .NET 9: Base64Url encoding
```csharp
ReadOnlySpan<byte> bytes = ...;
string encoded = Base64Url.EncodeToString(bytes);
```

### .NET 9: LINQ `CountBy`
```csharp
string sourceText = """
	Lorem ipsum dolor sit amet, consectetur adipiscing elit.
	Sed non risus. Suspendisse lectus tortor, dignissim sit amet,
	adipiscing nec, ultricies sed, dolor. Cras elementum ultrices amet diam.
""";

KeyValuePair<string, int> mostFrequentWord = sourceText
	.Split(new char[] { ' ', '.', ',' }, StringSplitOptions.RemoveEmptyEntries)
	.Select(word => word.ToLowerInvariant())
	.CountBy(word => word)
	.MaxBy(pair => pair.Value);

Console.WriteLine(mostFrequentWord.Key); // amet
```

### .NET 9: `JsonSerializerOptions` indentation
```csharp
var options = new JsonSerializerOptions
{
	WriteIndented = true,
	IndentCharacter = '\t',
	IndentSize = 2,
};

string json = JsonSerializer.Serialize(new { Value = 1 }, options);
Console.WriteLine(json);
```

