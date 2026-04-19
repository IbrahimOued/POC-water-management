# Smart Commit Command

## Purpose

Create **clean, atomic, and meaningful commits** by:

* Grouping related changes automatically
* Enforcing quality checks
* Generating high-signal commit messages

This avoids:

* “random mixed commits”
* broken builds
* unreadable history

---

## Execution Steps

### 1. Inspect Repository State

Run:

```bash
git status
```

* If nothing staged → STOP and ask what to stage
* If too many unrelated files staged → suggest regrouping

---

### 2. Analyze Staged Changes

Run:

```bash
git diff --cached
```

Then:

* Identify **change clusters** by:

  * Feature
  * Bug fix
  * Refactor
  * File proximity
  * Naming patterns

Group files into **logical commit units**

---

### 3. Detect Change Types

For each group, classify:

* `feat` → new functionality
* `fix` → bug fix
* `refactor` → no behavior change
* `perf` → performance improvement
* `test` → tests added/updated
* `docs` → documentation
* `chore` → tooling/config

If multiple types → split into multiple commits

---

### 4. Regroup Staging (CRITICAL)

If staged changes are mixed:

1. Unstage everything:

   ```bash
   git reset
   ```

2. Re-stage per group:

   ```bash
   git add <files for group 1>
   git add <files for group 2>
   ```

NEVER commit unrelated changes together.

---

### 5. Run Quality Gates

#### Lint & Format (TypeScript / Angular)

```bash
npm run lint
npm run format
```

OR fallback:

```bash
npx eslint . --fix
npx prettier --write .
```

---

#### Tests

```bash
npm test -- --watch=false
```

* If tests fail → STOP
* Report failing tests with file + error
* DO NOT COMMIT

---

#### Optional (if present)

```bash
npm run build
```

* Catch Angular build errors early

---

### 6. Validate Commit Quality

Before committing, verify:

* [ ] One logical change per commit
* [ ] No debug code / console.log
* [ ] No commented dead code
* [ ] No unrelated file changes
* [ ] Tests pass
* [ ] Lint passes

---

### 7. Generate Commit Message

## Format

```bash
<type>(<scope>): <short description>

<body>

<footer>
```

---

### Rules

#### Type

* Must be one of: feat, fix, refactor, perf, test, docs, chore

#### Scope (Angular-aware)

Use meaningful scope:

* `component`
* `service`
* `auth`
* `ui`
* `api`
* `routing`
* `state`
* `core`

#### Short Description

* ≤ 72 characters
* Imperative mood
* No vague wording

BAD:

```
fix stuff
update code
```

GOOD:

```
fix(auth): handle token expiration in interceptor
```

---

### Body (REQUIRED for non-trivial changes)

Explain:

* What changed
* Why it changed
* Any side effects

---

### Footer (OPTIONAL)

* Breaking changes
* Related tickets

Example:

```
BREAKING CHANGE: auth service now requires refresh token
Closes #123
```

---

### 8. Commit Per Group

For each group:

```bash
git commit -m "<message>"
```

---

## Output Example

```bash
feat(auth): add JWT refresh mechanism

Implements automatic token refresh using HTTP interceptor.
Prevents user logout on token expiration.

Closes #45
```

---

## Advanced Grouping Heuristics

Group files together if:

* Same feature folder
* Same naming prefix (user.*, auth.*)
* Same Angular module / standalone component tree
* Same concern (UI vs service vs state)

---

## Red Flags (MUST STOP)

* Mixed refactor + feature in same commit
* Formatting-only changes mixed with logic changes
* Large commit touching unrelated modules
* Failing tests
* Build errors

---

## Optional Enhancements

If commit is large:

→ Suggest splitting:

* “Extract refactor into separate commit”
* “Isolate API changes from UI changes”

---

## Philosophy

A commit should:

* Be **reviewable in isolation**
* Be **revertable safely**
* Tell a **clear story**

Bad commits slow teams down.
Good commits scale teams.

---

## Example (Angular)

```bash
refactor(component): simplify dashboard data flow

Replaced nested subscriptions with switchMap.
Moved data transformation to service layer.

Improves readability and prevents memory leaks.
```

---

## Final Rule

> If you cannot explain the change clearly in one commit message →
> the commit is too big or not well scoped.
