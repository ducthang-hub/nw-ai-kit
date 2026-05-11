---
name: 'coding-standards-ai-kit'
description: 'C# and general clean code standards covering naming conventions, design rules, and function/comment guidelines. Use this skill whenever the user asks about coding standards, clean code, naming conventions (PascalCase, camelCase, interface prefix), KISS principle, Boy Scout Rule, dependency injection, Law of Demeter, magic numbers, flag arguments, single responsibility at the function level, negative conditionals, explanatory variables, or code readability. Also trigger when the user asks how to name a class/method/variable, whether a function is doing too much, how to structure code for maintainability, or needs a code quality review against established conventions.'
---


# Coding Standards

**Code is clean if it can be understood easily – by everyone on the team.**

Clean code can be read and enhanced by a developer other than its original author. With understandability comes readability, changeability, extensibility and maintainability.

## Related skills
- [csharp-14-dotnet-10-ai-kit](.agents/skills/csharp-14-dotnet-10-ai-kit/SKILL.md)
- [csharp-12-dotnet-8-ai-kit](.agents/skills/csharp-12-dotnet-8-ai-kit/SKILL.md)

## General Rules

1. **Follow standard conventions** - Adhere to established coding standards consistently
2. **Keep it simple stupid (KISS)** - Simpler is always better. Reduce complexity as much as possible
3. **Boy scout rule** - Leave the campground cleaner than you found it
4. **Always find root cause** - Always look for the root cause of a problem

## Design Rules

1. **Keep configurable data at high levels** - Configuration should be easily accessible and modifiable
2. **Prefer polymorphism to if/else or switch/case** - Use object-oriented principles for extensibility
3. **Separate multi-threading code** - Isolate concurrent code for clarity and safety
4. **Prevent over-configurability** - Don't make everything configurable without purpose
5. **Use dependency injection** - Enable loose coupling and testability
6. **Follow Law of Demeter** - A class should know only its direct dependencies

## Understandability Tips

1. **Be consistent** - If you do something a certain way, do all similar things the same way
2. **Use explanatory variables** - Make variable names self-documenting
3. **Encapsulate boundary conditions** - Put boundary condition processing in one place
4. **Prefer dedicated value objects to primitive types** - Use domain-specific types
5. **Avoid logical dependency** - Don't write methods that depend on something else in the same class
6. **Avoid negative conditionals** - Prefer positive conditions for readability

## Naming Rules

1. **Choose descriptive and unambiguous names** - Names should clearly express intent
2. **Make meaningful distinctions** - Avoid similar names that don't clarify differences
3. **Use pronounceable names** - Names should be easy to discuss verbally
4. **Use searchable names** - Avoid single-letter variables except for loop counters
5. **Replace magic numbers with named constants** - Use meaningful constant names
6. **Avoid encodings** - Don't append prefixes or type information to names

### C# Specific Naming Conventions

- **PascalCase**: Component names, method names, public members, classes, interfaces
- **camelCase**: Private fields, local variables, method parameters
- **Interface prefix**: Use "I" prefix for interfaces (e.g., `IUserService`)
- **Constants**: Use PascalCase for constants (`MaxRetryCount`)
- **Private fields**: Use camelCase, optionally with underscore prefix (`_userName`)

## Function Rules

1. **Small** - Functions should be small and focused
2. **Do one thing** - Single Responsibility Principle at function level
3. **Use descriptive names** - Function names should describe their intent clearly
4. **Prefer fewer arguments** - Minimize the number of parameters
5. **Have no side effects** - Functions should not have hidden behaviors
6. **Don't use flag arguments** - Split methods into independent methods instead

### Function Examples

```csharp
// GOOD - Descriptive name, single purpose, few parameters
public async Task<User> GetUserByIdAsync(int userId, CancellationToken cancellationToken)
{
    return await _userRepository.GetByIdAsync(userId, cancellationToken);
}

// BAD - Unclear name, flag parameter
public async Task<User> ProcessUser(int userId, bool includeDetails, bool updateCache)
{
    // Complex logic with multiple responsibilities
}

// BETTER - Split into focused methods
public async Task<User> GetUserAsync(int userId, CancellationToken cancellationToken)
{
    return await _userRepository.GetByIdAsync(userId, cancellationToken);
}

public async Task<UserDetails> GetUserWithDetailsAsync(int userId, CancellationToken cancellationToken)
{
    return await _userRepository.GetWithDetailsAsync(userId, cancellationToken);
}
```

## Comment Rules

1. **Always try to explain yourself in code** - Code should be self-documenting
2. **Don't be redundant** - Don't repeat what the code already says
3. **Don't add obvious noise** - Avoid comments that state the obvious
4. **Don't use closing brace comments** - Modern IDEs handle this
5. **Don't comment out code** - Use version control instead, just remove dead code
6. **Use as explanation of intent** - Explain why, not what
7. **Use as clarification of code** - Clarify complex algorithms or business rules
8. **Use as warning of consequences** - Alert about potential issues or side effects

### Comment Examples

```csharp
// GOOD - Explains business reasoning
// We retry up to 3 times because the external service occasionally
// returns transient errors during high load periods
var retryPolicy = Policy.Handle<HttpRequestException>()
    .WaitAndRetryAsync(3, retryAttempt => TimeSpan.FromSeconds(Math.Pow(2, retryAttempt)));

// BAD - States the obvious
// Increment counter by 1
counter++;

// GOOD - Warning about consequences
// DANGER: This method permanently deletes user data and cannot be undone
public async Task DeleteUserPermanentlyAsync(int userId)
{
    // Implementation
}
```

## Source Code Structure

1. **Separate concepts vertically** - Use whitespace to separate different ideas
2. **Related code should appear vertically dense** - Keep related code close together
3. **Declare variables close to their usage** - Minimize variable scope
4. **Dependent functions should be close** - Place called functions near callers
5. **Similar functions should be close** - Group related functionality
6. **Place functions in downward direction** - Public methods at top, private below
7. **Keep lines short** - Aim for 80-120 characters per line
8. **Don't use horizontal alignment** - Avoid aligning assignments or declarations
9. **Use white space to associate related things** - Group related statements
10. **Don't break indentation** - Maintain consistent indentation levels

## Objects and Data Structures

1. **Hide internal structure** - Encapsulate implementation details
2. **Prefer data structures for simple data** - Use classes for behavior, structs for data
3. **Avoid hybrid structures** - Don't mix objects and data structures
4. **Should be small** - Classes should have focused responsibilities
5. **Do one thing** - Single Responsibility Principle
6. **Small number of instance variables** - Minimize state complexity
7. **Variables should have descriptive names** - No abbreviations or negatives
8. **Base class should know nothing about derivatives** - Avoid tight coupling
9. **Better to have many functions than conditional behavior** - Prefer polymorphism
10. **Prefer non-static methods to static methods** - Enable better testing and flexibility

### Class Structure Example

```csharp
// GOOD - Focused responsibility, clear structure
public class UserValidator
{
    private readonly IUserRepository _userRepository;
    private readonly ILogger<UserValidator> _logger;

    public UserValidator(IUserRepository userRepository, ILogger<UserValidator> logger)
    {
        _userRepository = userRepository ?? throw new ArgumentNullException(nameof(userRepository));
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
    }

    public async Task<ValidationResult> ValidateAsync(User user, CancellationToken cancellationToken)
    {
        if (user == null) return ValidationResult.Invalid("User cannot be null");
        
        List<string> errors = [];
        
        if (string.IsNullOrWhiteSpace(user.Email))
            errors.Add("Email is required");
            
        if (await IsEmailTakenAsync(user.Email, cancellationToken))
            errors.Add("Email is already in use");
            
        return errors.Any() 
            ? ValidationResult.Invalid(errors) 
            : ValidationResult.Valid();
    }

    private async Task<bool> IsEmailTakenAsync(string email, CancellationToken cancellationToken)
    {
        var existingUser = await _userRepository.GetByEmailAsync(email, cancellationToken);
        return existingUser != null;
    }
}
```

## Test Guidelines

1. **One assert per test** - Focus each test on a single behavior
2. **Readable** - Tests should be easy to understand
3. **Fast** - Tests should execute quickly
4. **Independent** - Tests should not depend on each other
5. **Repeatable** - Tests should produce consistent results

### Test Example

```csharp
[Fact]
public async Task ValidateAsync_WhenUserIsNull_ShouldReturnInvalidResult()
{
    // Arrange
    var validator = new UserValidator(_mockRepository.Object, _mockLogger.Object);

    // Act
    var result = await validator.ValidateAsync(null, CancellationToken.None);

    // Assert
    result.IsValid.Should().BeFalse();
    result.Errors.Should().Contain("User cannot be null");
}
```

## Code Smells to Avoid

1. **Rigidity** - Software is difficult to change; small changes cause cascading changes
2. **Fragility** - Software breaks in many places due to a single change
3. **Immobility** - Cannot reuse parts of code in other projects due to high effort and risk
4. **Needless Complexity** - Over-engineering solutions
5. **Needless Repetition** - Duplication of code without abstraction
6. **Opacity** - Code is hard to understand and unclear in intent

## Microsoft Guidelines

Follow the official Microsoft C# coding conventions: [C# Coding Conventions](https://docs.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions)

## Related Standards

- [Logging Standards](logging-standards.instructions.md) - Logging best practices
- [SOLID Principles](solid-principles.instructions.md) - Object-oriented design principles

## External References

- [Clean Code Summary](https://gist.github.com/wojteklu/73c6914cc446146b8b533c0988cf8d29)
- [Microsoft C# Style Guide](https://docs.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/)

## Built from

https://netwealth.atlassian.net/wiki/spaces/BS/pages/52628480/Coding+Standards