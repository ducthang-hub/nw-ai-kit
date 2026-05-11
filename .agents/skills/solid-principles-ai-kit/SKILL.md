---
name: 'solid-principles-ai-kit'
description: 'SOLID principles for object-oriented design in .NET/C#. Use this skill whenever the user asks about SOLID principles, Single Responsibility Principle (SRP), Open/Closed Principle (OCP), Liskov Substitution Principle (LSP), Interface Segregation Principle (ISP), or Dependency Inversion Principle (DIP). Also trigger when the user asks how to refactor a class that does too many things, how to avoid modifying existing code when adding new features, how to use interfaces to decouple dependencies, how to spot god classes or bloated services, whether to split a class or service, how to structure dependency injection, or when unit tests are brittle and hard to mock — even if the user does not explicitly name the SOLID principle involved.'
---


# SOLID Principles

The SOLID principles are fundamental design principles for object-oriented programming that help create maintainable, flexible, and scalable code.

## S - Single Responsibility Principle (SRP)

**A class should do one thing and only that one thing.**

### How to Spot SRP Violations:
- Hard to name classes clearly
- Massive classes with many responsibilities  
- Big methods that do multiple things
- Large unit tests that test multiple behaviors
- Hard to mock and stub dependencies

### Example

```csharp
// BAD - Multiple responsibilities
public class UserManager
{
    public void CreateUser(User user) { /* Create user logic */ }
    public void SendWelcomeEmail(User user) { /* Email logic */ }
    public void LogUserCreation(User user) { /* Logging logic */ }
    public void ValidateUser(User user) { /* Validation logic */ }
}

// GOOD - Single responsibility
public class UserService
{
    private readonly IUserRepository _userRepository;
    private readonly IEmailService _emailService;
    private readonly IUserValidator _userValidator;
    private readonly ILogger<UserService> _logger;

    public async Task<User> CreateUserAsync(CreateUserRequest request, CancellationToken cancellationToken)
    {
        var user = new User(request.Email, request.Name);
        
        await _userValidator.ValidateAsync(user, cancellationToken);
        var createdUser = await _userRepository.CreateAsync(user, cancellationToken);
        
        await _emailService.SendWelcomeEmailAsync(createdUser.Email, cancellationToken);
        _logger.LogInformation("User {UserId} created successfully", createdUser.Id);
        
        return createdUser;
    }
}
```

## O - Open/Closed Principle (OCP)

**You should be able to extend the behavior of a class, but not change the original.**

### How to Spot OCP Violations:
- Frequent refactoring of existing code for new features
- Lots of retesting when adding functionality
- Brittle unit tests that break with changes
- Refactoring has side effects on existing code

### Example

```csharp
// BAD - Violates OCP, must modify for new payment types
public class PaymentProcessor
{
    public void ProcessPayment(Payment payment)
    {
        if (payment.Type == "CreditCard")
        {
            // Credit card processing logic
        }
        else if (payment.Type == "PayPal")
        {
            // PayPal processing logic
        }
        // Adding new payment type requires modifying this method
    }
}

// GOOD - Open for extension, closed for modification
public interface IPaymentProcessor
{
    Task ProcessAsync(Payment payment, CancellationToken cancellationToken);
}

public class CreditCardProcessor : IPaymentProcessor
{
    public async Task ProcessAsync(Payment payment, CancellationToken cancellationToken)
    {
        // Credit card specific processing
        await ProcessCreditCardAsync(payment, cancellationToken);
    }
}

public class PayPalProcessor : IPaymentProcessor
{
    public async Task ProcessAsync(Payment payment, CancellationToken cancellationToken)
    {
        // PayPal specific processing
        await ProcessPayPalAsync(payment, cancellationToken);
    }
}

// PaymentService can handle new payment types without modification
public class PaymentService
{
    private readonly Dictionary<string, IPaymentProcessor> _processors;

    public PaymentService(IEnumerable<IPaymentProcessor> processors)
    {
        _processors = processors.ToDictionary(p => p.GetType().Name.Replace("Processor", ""));
    }

    public async Task ProcessPaymentAsync(Payment payment, CancellationToken cancellationToken)
    {
        if (_processors.TryGetValue(payment.Type, out var processor))
        {
            await processor.ProcessAsync(payment, cancellationToken);
        }
        else
        {
            throw new NotSupportedException($"Payment type {payment.Type} is not supported");
        }
    }
}
```

## L - Liskov Substitution Principle (LSP)

**Subclasses should behave nicely when used in place of their parent class.**

### How to Spot LSP Violations:
- Child classes try to do less than parent
- `typeof` or `is` checks for specific implementations
- Hiding and stubbing parent methods
- Polymorphic if statements

### Example

```csharp
// BAD - Violates LSP
public class Bird
{
    public virtual void Fly() { /* Flying logic */ }
}

public class Penguin : Bird
{
    public override void Fly()
    {
        throw new NotSupportedException("Penguins cannot fly!");
    }
}

// GOOD - Proper abstraction
public abstract class Bird
{
    public abstract void Move();
}

public class FlyingBird : Bird
{
    public override void Move() => Fly();
    protected virtual void Fly() { /* Flying logic */ }
}

public class SwimmingBird : Bird
{
    public override void Move() => Swim();
    protected virtual void Swim() { /* Swimming logic */ }
}

public class Eagle : FlyingBird
{
    protected override void Fly() { /* Eagle-specific flying */ }
}

public class Penguin : SwimmingBird
{
    protected override void Swim() { /* Penguin-specific swimming */ }
}
```

## I - Interface Segregation Principle (ISP)

**Avoid fat interfaces - clients should not be forced to depend on interfaces they don't use.**

### How to Spot ISP Violations:
- Big interfaces with many unrelated methods
- `NotImplementedException` in implementations
- Empty implementations of interface methods
- Comments like "Not needed" or "Don't use that"

### Example

```csharp
// BAD - Fat interface
public interface IWorker
{
    void Work();
    void Eat();
    void Sleep();
    void TakeBathroom();
}

public class HumanWorker : IWorker
{
    public void Work() { /* Implementation */ }
    public void Eat() { /* Implementation */ }
    public void Sleep() { /* Implementation */ }
    public void TakeBathroom() { /* Implementation */ }
}

public class RobotWorker : IWorker
{
    public void Work() { /* Implementation */ }
    public void Eat() { throw new NotImplementedException(); } // Robots don't eat
    public void Sleep() { throw new NotImplementedException(); } // Robots don't sleep
    public void TakeBathroom() { throw new NotImplementedException(); } // Robots don't use bathroom
}

// GOOD - Segregated interfaces
public interface IWorkable
{
    void Work();
}

public interface IBiologicalNeeds
{
    void Eat();
    void Sleep();
    void TakeBathroom();
}

public class HumanWorker : IWorkable, IBiologicalNeeds
{
    public void Work() { /* Implementation */ }
    public void Eat() { /* Implementation */ }
    public void Sleep() { /* Implementation */ }
    public void TakeBathroom() { /* Implementation */ }
}

public class RobotWorker : IWorkable
{
    public void Work() { /* Implementation */ }
    // No need to implement biological needs
}
```

## D - Dependency Inversion Principle (DIP)

**Don't create dependencies in child objects, instead inject them. Inject them through an interface.**

### How to Spot DIP Violations:
- Tight coupling between classes
- `new` statements creating dependencies in code
- No Dependency Injection / Inversion of Control
- Cannot mock, stub, or fake dependencies for testing
- When unit tests break, you have to debug implementation details

### Example

```csharp
// BAD - Violates DIP
public class UserService
{
    private readonly SqlUserRepository _userRepository; // Tight coupling to concrete class

    public UserService()
    {
        _userRepository = new SqlUserRepository(); // Creating dependency
    }

    public User GetUser(int id)
    {
        return _userRepository.GetById(id);
    }
}

// GOOD - Follows DIP
public interface IUserRepository
{
    Task<User> GetByIdAsync(int id, CancellationToken cancellationToken);
    Task<User> CreateAsync(User user, CancellationToken cancellationToken);
}

public class UserService
{
    private readonly IUserRepository _userRepository; // Depend on abstraction

    public UserService(IUserRepository userRepository) // Dependency injection
    {
        _userRepository = userRepository ?? throw new ArgumentNullException(nameof(userRepository));
    }

    public async Task<User> GetUserAsync(int id, CancellationToken cancellationToken)
    {
        return await _userRepository.GetByIdAsync(id, cancellationToken);
    }
}

// Implementation can be easily swapped
public class SqlUserRepository : IUserRepository
{
    public async Task<User> GetByIdAsync(int id, CancellationToken cancellationToken)
    {
        // SQL implementation
    }
}

public class CosmosUserRepository : IUserRepository
{
    public async Task<User> GetByIdAsync(int id, CancellationToken cancellationToken)
    {
        // Cosmos DB implementation
    }
}
```

## Benefits of Following SOLID

1. **Maintainability** - Code is easier to understand and modify
2. **Testability** - Dependencies can be easily mocked and tested
3. **Flexibility** - New features can be added without breaking existing code
4. **Reusability** - Components can be reused in different contexts
5. **Scalability** - Architecture can grow and evolve over time

## Integration with .NET Dependency Injection

```csharp
// Program.cs - Register dependencies following DIP
var builder = WebApplication.CreateBuilder(args);

// Register interfaces and implementations
builder.Services.AddScoped<IUserRepository, SqlUserRepository>();
builder.Services.AddScoped<IUserValidator, UserValidator>();
builder.Services.AddScoped<IEmailService, EmailService>();
builder.Services.AddScoped<UserService>();

// Register multiple implementations for OCP
builder.Services.AddTransient<IPaymentProcessor, CreditCardProcessor>();
builder.Services.AddTransient<IPaymentProcessor, PayPalProcessor>();
builder.Services.AddTransient<IPaymentProcessor, StripeProcessor>();

var app = builder.Build();
```

## Testing with SOLID Principles

```csharp
public class UserServiceTests
{
    private readonly Mock<IUserRepository> _mockUserRepository;
    private readonly Mock<IUserValidator> _mockUserValidator;
    private readonly Mock<IEmailService> _mockEmailService;
    private readonly Mock<ILogger<UserService>> _mockLogger;
    private readonly UserService _userService;

    public UserServiceTests()
    {
        _mockUserRepository = new Mock<IUserRepository>();
        _mockUserValidator = new Mock<IUserValidator>();
        _mockEmailService = new Mock<IEmailService>();
        _mockLogger = new Mock<ILogger<UserService>>();
        
        _userService = new UserService(
            _mockUserRepository.Object,
            _mockUserValidator.Object,
            _mockEmailService.Object,
            _mockLogger.Object
        );
    }

    [Fact]
    public async Task GetUserAsync_WhenUserExists_ShouldReturnUser()
    {
        // Arrange
        var expectedUser = new User { Id = 1, Email = "test@example.com" };
        _mockUserRepository
            .Setup(r => r.GetByIdAsync(1, It.IsAny<CancellationToken>()))
            .ReturnsAsync(expectedUser);

        // Act
        var result = await _userService.GetUserAsync(1, CancellationToken.None);

        // Assert
        result.Should().BeEquivalentTo(expectedUser);
        _mockUserRepository.Verify(r => r.GetByIdAsync(1, It.IsAny<CancellationToken>()), Times.Once);
    }
}
```

## Related Guidelines

- [Coding Standards](coding-standards.instructions.md) - General clean code principles
- [Dependency Injection in .NET](https://docs.microsoft.com/en-us/dotnet/core/extensions/dependency-injection)

## External References

- [Uncle Bob's Principles of OOD](http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod)
- [Design Patterns in .NET](https://www.dofactory.com/net/design-patterns)
- [SOLID Principles in C#](https://docs.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/architectural-principles)


## Built from

https://netwealth.atlassian.net/wiki/spaces/BS/pages/52598630/SOLID+Coding+Principles