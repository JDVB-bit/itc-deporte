# AGENTS.md — ITC Deportes

## 1. Project Overview

ITC Deportes is a sports competition management platform developed for Escuela Tecnológica Instituto Técnico Central (ETITC).

Its purpose is to centralize school sports competitions, schedules, results, standings, statistics and tournament administration.

**Project slogan:** TODO EL INTERCURSOS, EN UN SOLO LUGAR.

Main repository: https://github.com/JDVB-bit/itc-deporte

Current application: https://itc-deportes.streamlit.app/

## 2. Main Objective

Evolve ITC Deportes into a modern, scalable, secure and maintainable web application.

The project is progressively migrating from Streamlit to an independent frontend and backend architecture.

Preserve existing functionality, business rules, data integrity and valid previous work.

Never assume that replacing an existing implementation with a simpler one is acceptable.

## 3. Technology Stack

### Current system
- Python
- Streamlit
- Supabase
- PostgreSQL
- Supabase Auth
- pytest

### Target architecture

Frontend:
- React
- Vite
- TypeScript
- Tailwind CSS
- Lucide Icons
- Recharts when necessary

Backend:
- Python
- FastAPI
- Pydantic

Database and authentication:
- Supabase
- PostgreSQL
- Supabase Auth
- Row Level Security (RLS)

Deployment target:
- Frontend: Cloudflare Pages
- Backend: Render

Do not introduce alternative technologies without a clear technical justification and approval when the decision changes the architecture.

## 4. Architecture Principles

Use separation of concerns and clean architecture principles where appropriate.

Expected responsibilities:

- Domain: entities, business rules and core concepts.
- Application: use cases and application orchestration.
- Infrastructure: persistence, database access and external integrations.
- API: HTTP endpoints, request validation, authentication and dependencies.
- Frontend: pages, components, navigation and presentation state.

Business rules must not depend on Streamlit, React or HTTP transport details.

Avoid unnecessary abstractions, duplicated logic and excessive complexity.

Inspect the existing architecture before deciding where new code belongs.

## 5. Functional Requirements

The system must preserve and progressively migrate existing capabilities:

- Competition management.
- Tournament phases.
- Team registration and removal.
- Group assignment and draws.
- Match scheduling and calendars.
- Match results.
- Standings and statistics.
- Knockout brackets.
- Cards and sanctions where applicable.

Supported sports:
- Microfútbol.
- Baloncesto.
- Balonmano.
- Voleibol.

User roles:
- Visitante.
- Registrador.
- Administrador.

Permissions must be enforced by the backend, not only by frontend visibility.

Sport-specific scoring and classification rules must be verified rather than assumed.

## 6. Mandatory Development Rules

### Preserve existing functionality
- Do not remove features without explicit approval.
- Do not rewrite entire modules unnecessarily.
- Do not change business rules without justification.
- Do not modify unrelated functionality.
- Do not introduce regressions.
- Inspect dependencies before changing interfaces or contracts.

### Code quality
- Keep modules focused and responsibilities clear.
- Use appropriate typing and validation.
- Avoid unnecessary dependencies.
- Follow existing naming and coding conventions.
- Handle errors consistently.
- Document important architectural decisions.

### Security
- Never expose credentials, tokens or secrets.
- Never commit `.env` files.
- Do not use Supabase service-role credentials for ordinary user requests.
- Validate JWTs on the backend.
- Enforce authorization server-side.
- Preserve and verify RLS policies.
- Never trust roles or permissions supplied by the frontend.
- Validate incoming data.

## 7. Testing Requirements

Run the relevant tests after every meaningful change.

Consider:
- Unit tests.
- Integration tests.
- API tests.
- Authentication and authorization tests.
- Database and persistence tests.
- Frontend tests.
- Regression tests.

Never weaken or delete tests just to obtain a passing result.

Report:
- Tests executed.
- Tests passed.
- Tests failed.
- Tests skipped.
- Remaining issues.

A skipped test is not a passing test.

Never claim that a change is tested if the corresponding tests were not executed.

## 8. Migration Rules

Migration must be incremental and verifiable.

General stages:

1. Audit the existing application.
2. Document business rules and data structures.
3. Prepare the FastAPI backend.
4. Implement the React frontend.
5. Integrate authentication, permissions and persistence.
6. Verify functional parity.
7. Deploy and validate production.
8. Retire Streamlit only after successful verification.

Do not remove or disable the existing Streamlit application prematurely.

The existing database and valid data must be preserved.

## 9. Git Workflow

- Keep `main` stable.
- Work on dedicated feature or fix branches.
- Inspect `git status` before modifying files.
- Review diffs before finishing.
- Use descriptive commit messages.
- Never overwrite uncommitted user changes.
- Never perform destructive resets without explicit approval.
- Never delete stashes without approval.
- Never force-push without approval.
- Do not commit, push, merge or deploy without explicit user authorization.

## 10. Agent Responsibilities

### OpenCode
Primary local implementation agent.

Responsible for:
- Repository inspection.
- Code implementation.
- Refactoring.
- Test execution.
- Debugging.
- Integration verification.
- Technical implementation reports.

### ChatGPT
Architecture, planning and coordination assistant.

Responsible for:
- Architecture decisions and analysis.
- Migration planning.
- API and component contracts.
- Technical task definitions.
- Implementation reviews.
- Acceptance criteria.
- Documentation consistency.

### Claude
Independent technical reviewer and supporting implementation agent.

Responsible for:
- Architecture audits.
- Security reviews.
- Complex code analysis.
- Contract validation.
- Edge-case identification.
- Refactoring recommendations.
- Independent implementation reviews.

All agents must respect the same repository contracts and approved architectural decisions.

Do not assume another agent's work is automatically known. Inspect the actual repository and Git history.

## 11. Documentation

Before starting a task, inspect:

- `AGENTS.md`
- `docs/PROJECT_STATUS.md`, if present.
- Relevant files under `docs/`.
- Existing technical contracts.
- Relevant tests.
- Current Git status and branch.

Keep documentation consistent with the actual implementation.

Update `docs/PROJECT_STATUS.md` when a meaningful milestone, migration stage or architectural decision changes.

Never invent completed features, test results or deployment status.

## 12. Required Working Process

Before implementing:

1. Inspect the repository and current branch.
2. Read relevant documentation and contracts.
3. Identify affected files and dependencies.
4. Understand existing behavior.
5. Define the expected result.
6. Identify regression risks.

After implementing:

1. Review the diff.
2. Execute relevant tests.
3. Verify compatibility.
4. Report modified files.
5. Report test results.
6. Document remaining risks and pending tasks.

If requirements are ambiguous or conflict with existing contracts, stop and report the issue before making risky changes.

## 13. Final Priority

When making technical decisions, prioritize:

1. Correctness and stability.
2. Preservation of existing functionality.
3. Security and data integrity.
4. Business-rule correctness.
5. Maintainability and architecture.
6. User experience.
7. Performance and scalability.
8. New features.

**Final principle:** Make small, verifiable and well-documented changes. Preserve valid existing work and never sacrifice system reliability for implementation speed.