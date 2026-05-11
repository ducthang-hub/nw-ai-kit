---
name: 'on-demand-guidelines-ai-kit'
description: 'On-Demand Confluence Guidelines providing fetch instructions and page IDs for detailed implementation documentation that should be retrieved live via mcp_atlassian_getConfluencePage. Use this skill whenever the user asks about Azure Cosmos DB selection criteria, NoSQL vs SQL database decisions, polyglot persistence, Cosmos DB vs Table Storage vs Blob Storage comparisons, zero downtime deployments, rolling/blue-green/canary deployment strategies, session state during deployments, FusionCache with zero downtime, Azure App Gateway configuration, async microservice communication, Kafka vs Azure Service Bus selection, event-driven architecture, pub/sub messaging patterns, message ordering, schema registries, dead letter queues, or graceful shutdown patterns. Also trigger when working on deployment safety checklists, database schema migrations during deployments, or any topic that maps to stored Confluence documentation.'
---


# On-Demand Guidelines

These guidelines are available on-demand through MCP Atlassian tools. They contain detailed implementation guidance that should be accessed when needed rather than stored in full in the codebase.

**Instructions for AI Agents:** Use MCP Atlassian tools (`mcp_atlassian_getConfluencePage`) to retrieve the full content of these pages when working on related features.

---

## 1. Azure Cosmos DB Guidelines

### When to Use Azure Cosmos DB in Microservices

| Property | Value |
|----------|-------|
| **Page ID** | `1177485326` |
| **Cloud ID** | `3a4e81ca-adbe-478d-9524-f92a809d5953` |
| **Link** | https://netwealth.atlassian.net/wiki/spaces/BS/pages/1177485326/When+to+Use+Azure+Cosmos+DB+in+Microservices |

**When to Fetch This Guideline:**
- User asks about database selection or storage options
- Discussing NoSQL vs SQL database choices
- Working on features requiring global distribution or high availability
- Evaluating Cosmos DB for a new microservice
- Questions about schema-less data storage
- Comparing Azure storage solutions (Table Storage, SQL, Cosmos DB, Blob Storage)

**Topic Keywords:**
`cosmos db`, `nosql`, `database selection`, `global distribution`, `high availability`, `schema-less storage`, `azure table storage`, `polyglot persistence`, `event-driven`, `multi-tenant`, `latency requirements`

**Content Summary:**
- Decision matrix for when to use Cosmos DB vs alternatives
- Use case analysis: global distribution, polyglot persistence, scalability, event-driven architecture
- Comparison table: Cosmos DB vs Table Storage vs SQL vs Blob Storage
- Cost sensitivity considerations and when to avoid Cosmos DB
- Real-world examples (NW Workflow, Bulk Reporting)

---

## 2. Zero Downtime Deployment (Website)

### Zero Downtime - Netweath Website

| Property | Value |
|----------|-------|
| **Page ID** | `716570693` |
| **Cloud ID** | `3a4e81ca-adbe-478d-9524-f92a809d5953` |
| **Link** | https://netwealth.atlassian.net/wiki/spaces/BS/pages/716570693/Zero+Downtime+-+Netweath+Website |

**When to Fetch This Guideline:**
- Working on Netwealth Website deployment improvements
- Implementing session state management with FusionCache
- Configuring health check endpoints for deployments
- Setting up Azure App Gateway or load balancer configuration
- Implementing rolling deployment strategies
- Troubleshooting deployment-related downtime issues
- Planning authentication changes (cookie/OIDC)

**Topic Keywords:**
`zero downtime`, `netwealth website`, `rolling deployment`, `session state`, `fusioncache`, `health checks`, `azure app gateway`, `load balancer`, `authentication`, `oidc`, `cookie affinity`, `graceful shutdown`, `instance warm-up`, `draining connections`

**Content Summary:**
- Current deployment setup (Azure DevOps, Octopus, Azure VMs)
- Three deployment approaches: Rolling, Blue-Green, Canary
- Detailed considerations table with status and TODOs
- Session state handling with FusionCache
- Load balancer configuration and health probe setup
- Authentication strategies (cookie and OIDC)
- Monitoring and troubleshooting during deployments

---

## 3. Async Microservice Communication

### Async Microservice Communication Patterns

| Property | Value |
|----------|-------|
| **Page ID** | `576692004` |
| **Cloud ID** | `3a4e81ca-adbe-478d-9524-f92a809d5953` |
| **Link** | https://netwealth.atlassian.net/wiki/spaces/BS/pages/576692004/Async+Microservice+Communication |

**When to Fetch This Guideline:**
- Choosing between Kafka and Azure Service Bus
- Designing microservice-to-microservice communication
- Implementing event-driven architecture
- Setting up background processing or message queues
- Evaluating messaging patterns (pub/sub, queues)
- Performance comparisons between messaging platforms
- Working with message ordering, schemas, or large payloads

**Topic Keywords:**
`kafka`, `azure service bus`, `messaging`, `event-driven`, `microservice communication`, `async communication`, `pub/sub`, `message queue`, `event streaming`, `cqrs`, `event collaboration`, `schema management`, `message ordering`, `dead letter queue`, `backpressure`

**Content Summary:**
- Technology selection matrix: Kafka vs Azure Service Bus use cases
- Detailed comparison table covering 15+ features
- HTTP vs Kafka vs Azure Service Bus comparison
- Design patterns: CQRS, Event Carried State Transfer, Event Collaboration
- Message ordering, schemas, and large payload handling
- Scalability, fault tolerance, and latency considerations
- Kafka advantages: schema registry, replay, multi-subscriber support

---

## 4. Zero Downtime Deployments (General)

### Zero Downtime Deployments Best Practices

| Property | Value |
|----------|-------|
| **Page ID** | `714474123` |
| **Cloud ID** | `3a4e81ca-adbe-478d-9524-f92a809d5953` |
| **Link** | https://netwealth.atlassian.net/wiki/spaces/BS/pages/714474123/Zero+Downtime+Deployments |

**When to Fetch This Guideline:**
- Planning zero downtime deployment strategy for any service
- Working on database schema migrations during deployments
- Implementing feature flags for deployment safety
- Setting up CI/CD pipelines for zero downtime
- Troubleshooting deployment-related issues
- Designing rollback strategies
- Reviewing deployment readiness checklists

**Topic Keywords:**
`zero downtime`, `deployment strategy`, `database migrations`, `schema changes`, `feature flags`, `rollback strategy`, `ci/cd`, `load balancer`, `traffic management`, `background services`, `session state`, `caching`, `static assets`, `version compatibility`, `graceful shutdown`

**Content Summary:**
- Comprehensive concerns checklist (database, static assets, message contracts)
- Session state and caching strategies
- Load balancer and traffic management requirements
- Feature management and gradual rollout approaches
- Background services and long-running task handling
- Logging, monitoring, and app versioning
- Infrastructure, CI/CD, and dependency management considerations

---

## Usage Instructions for AI Agents

To retrieve the full content of these guidelines:

```typescript
// Example MCP call
await mcp_atlassian_getConfluencePage({
  cloudId: "3a4e81ca-adbe-478d-9524-f92a809d5953",
  pageId: "1177485326" // Use the Page ID from above
});
```

These guidelines are intentionally kept as references to avoid cluttering the instruction files with implementation details that change frequently. Always fetch the latest content from Confluence when working on related features.

## Built from

- https://netwealth.atlassian.net/wiki/spaces/BS/pages/1177485326/When+to+Use+Azure+Cosmos+DB+in+Microservices
- https://netwealth.atlassian.net/wiki/spaces/BS/pages/716570693/Zero+Downtime+-+Netweath+Website
- https://netwealth.atlassian.net/wiki/spaces/BS/pages/576692004/Async+Microservice+Communication
- https://netwealth.atlassian.net/wiki/spaces/BS/pages/714474123/Zero+Downtime+Deployments