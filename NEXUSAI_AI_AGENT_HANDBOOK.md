# NexusAI — AI Agent Handbook

**Original Project:** NexusAI  
**Original Creator:** HASIBUL ONLY  
**Repository:** https://github.com/mrhasibuldev/ai-breand  
**License:** Apache License 2.0

---

## Table of Contents

1. [NexusAI Identity](#nexusai-identity)
2. [Permanent Architecture Principles](#permanent-architecture-principles)
3. [No External AI Inference Dependency](#no-external-ai-inference-dependency)
4. [No Fallback Conversational Answer Masking](#no-fallback-conversational-answer-masking)
5. [No Fabricated Model Capabilities](#no-fabricated-model-capabilities)
6. [Source-of-Truth Documents](#source-of-truth-documents)
7. [Safe Development Rules](#safe-development-rules)
8. [Required Audit-Before-Change Workflow](#required-audit-before-change-workflow)
9. [Test-Before-Report Workflow](#test-before-report-workflow)
10. [Human Approval Requirements](#human-approval-requirements)
11. [Open-Source Contribution and Attribution Policy](#open-source-contribution-and-attribution-policy)

---

## NexusAI Identity

NexusAI is an **independent native AI Brain**, not a chatbot or wrapper around external AI models.

**Core Objective:**
- Develop its own neural intelligence
- Understand information
- Communicate naturally
- Reason
- Make decisions
- Learn from experience
- Perform tasks autonomously

**Conversation is only ONE capability of NexusAI.**

**Identity Requirement:**
- Every neural token must be produced by NexusAI's own weights
- No external hosted AI inference in the core intelligence path
- Native model-generated final responses
- Source and provenance visibility

---

## Permanent Architecture Principles

### 1. Model Independence

NexusAI must remain model-independent:
- Model replacement should not require architecture rewrites
- Checkpoint replacement must be safe and versioned
- Model registry enforces SHA-256 validation
- Provenance tracking is mandatory

### 2. Native Intelligence

Core reasoning, planning, decisions, orchestration, and final response generation must belong to NexusAI's own models:
- Internal knowledge and database provide context
- Source provenance must be preserved
- No hidden external AI service dependencies

### 3. Language Support

Bengali, English, and Banglish must be considered in the language architecture:
- Auto language mode should be the default design
- Language detection must be explicit
- Language switching must be traceable

### 4. Hardware Independence

CPU-first operation with optional GPU acceleration:
- No GPU hard requirements for basic functionality
- GPU support should be optional and detected at runtime
- Fallback to CPU must work

### 5. Controlled Learning

Learning and model changes must have evaluation, versioning, governance, and approval controls:
- No automatic model updates
- Checkpoint promotion requires verification
- Training requires separate authorization

---

## No External AI Inference Dependency

### Strict Prohibition

**STRICTLY PROHIBITED in the core intelligence path:**
- OpenAI API
- Anthropic API
- Google Gemini API
- Any third-party model API
- Any hosted AI inference service

### Allowed Use Cases

External AI APIs may be used for:
- Research and comparison (explicitly labeled)
- Benchmarking (with attribution)
- Testing (with clear documentation)

These must NOT be in the core user-facing response path.

### Verification Rule

When implementing any AI-related feature:
1. Check if it uses external AI inference
2. If yes, label it explicitly as "external"
3. Do not integrate it into the core response path
4. Document the reason for external use

---

## No Fallback Conversational Answer Masking

### Honest Labeling

Deterministic handlers must be explicitly labeled in routing traces:
- Greetings
- Math tools
- Metadata answers
- Any non-neural response

### Prohibition

**STRICTLY PROHIBITED:**
- Disguising deterministic responses as neural output
- Fabricating model capabilities
- Masking model failures with canned conversational fallbacks

### Provenance Tracking

Every response must include provenance:
- Model ID used
- Checkpoint hash
- Whether neural generation executed
- Routing decision

---

## No Fabricated Model Capabilities

### Evidence-Based Claims

Every capability claim must link to:
- Reproducible test
- Checkpoint hash
- Benchmark report
- Verifiable evidence

### Current Model Status

**Honest Reporting:**
- Core-01: Undertrained, English-biased word salad
- Core-02: Template collapse, ~5 memorized responses
- Core-03: 9.2% held-out numeric accuracy
- Core-04: Fluent but prompt-insensitive, narrow KB
- MediumTransformer: Gibberish-prone

**No Working Conversational Model:** All cores have limited generation quality

### Verification Before Claims

Before claiming a model capability:
1. Run verification tests
2. Check generation quality
3. Evaluate on held-out data
4. Document evidence
5. Report limitations honestly

---

## Source-of-Truth Documents

### Canonical Architecture Documents

These are the authoritative sources for architecture decisions:

1. **NEXUSAI_CANONICAL_MASTER_ARCHITECTURE.md** - Complete master architecture
2. **NEXUSAI_CENTRAL_BRAIN_LAYERED_ARCHITECTURE.md** - 17-module architecture
3. **NEXUSAI_FINAL_MEMORY_TAXONOMY.md** - 10-category memory system
4. **NEXUSAI_PERMANENT_IDENTITY.md** - Permanent identity specification

### Model Registry

**Location:** `packages/ai-core/ml-service/model_registry.py`

This is the authoritative source for:
- Model definitions
- Checkpoint locations
- SHA-256 hashes
- Expected parameters
- Model statuses

### Database Schema

**Location:** `database/migrations/`

These are the authoritative sources for:
- Table definitions
- Column types
- Relationships
- Constraints

### Before Making Changes

1. Read the relevant canonical document
2. Check the current implementation
3. Verify dependencies
4. Document the change
5. Update relevant documentation

---

## Safe Development Rules

### Prohibited Actions

**STRICTLY PROHIBITED:**
- Modifying model checkpoints without authorization
- Removing SHA-256 verification
- Bypassing model registry
- Adding external AI inference to core path
- Masking model failures
- Fabricating capabilities
- Removing provenance tracking
- Deleting historical documentation

### Required Actions

**REQUIRED:**
- Run tests before committing
- Update documentation for changes
- Preserve attribution
- Verify SHA-256 for new checkpoints
- Add tests for new features
- Review third-party licenses

### Change Approval

Before making significant changes:
1. Check if change affects core architecture
2. If yes, review canonical documents
3. Discuss with project maintainers
4. Get explicit approval if required
5. Document the decision

---

## Required Audit-Before-Change Workflow

### For Architecture Changes

1. **Identify Change:** What is being changed?
2. **Check Canonical Docs:** Does this contradict architecture?
3. **Check Implementation:** Does this match current code?
4. **Check Dependencies:** What depends on this?
5. **Check Tests:** Will tests need updates?
6. **Document:** Update relevant documentation
7. **Review:** Get approval if required
8. **Implement:** Make the change
9. **Test:** Run all tests
10. **Verify:** Verify the change works

### For Model Changes

1. **Check Registry:** Is model registered?
2. **Verify Checkpoint:** Does checkpoint exist and match SHA-256?
3. **Verify Tokenizer:** Is tokenizer compatible?
4. **Test Loading:** Does model load successfully?
5. **Test Inference:** Does inference work?
6. **Evaluate:** Check output quality
7. **Document:** Update model catalog
8. **Route:** Add routing logic if specialized
9. **Test:** Run model tests
10. **Commit:** Commit with evidence

### For Database Changes

1. **Check Schema:** Does table exist?
2. **Create Migration:** Create new migration file
3. **Test Migration:** Test on development database
4. **Update Models:** Update TypeScript/Python models
4. **Update API:** Update API if needed
5. **Test:** Run database tests
6. **Document:** Update database documentation
7. **Commit:** Commit with migration

---

## Test-Before-Report Workflow

### Before Reporting Completion

1. **Run All Tests:** `pnpm check`
2. **Verify Tests Pass:** All 297 tests must pass
3. **Verify Build:** `pnpm build` must succeed
4. **Verify Typecheck:** `pnpm typecheck` must succeed
5. **Verify Lint:** `pnpm lint` must succeed
6. **Verify Formatting:** `pnpm format:check` must succeed
7. **Manual Verification:** Test the feature manually
8. **Document Evidence:** Include test results in report
9. **Report Honestly:** Report actual status, not desired status

### Test Evidence

When reporting feature completion:
- Include test output
- Include screenshot if applicable
- Include verification evidence
- Report any limitations
- Report any blockers

---

## Human Approval Requirements

### Sensitive Actions

The following require human approval:

1. **Model Training**
   - New model training
   - Checkpoint replacement
   - Dataset changes

2. **Database Changes**
   - Schema modifications
   - Data migration
   - Data deletion

3. **Security Changes**
   - Authentication changes
   - Authorization changes
   - Secret rotation

4. **Architecture Changes**
   - Core brain modifications
   - Model registry changes
   - Routing logic changes

### Approval Process

1. **Document Change:** Create detailed description
2. **Review Impact:** Check what depends on this
3. **Create Test Plan:** How to verify safety
4. **Request Approval:** Get explicit approval
5. **Implement:** Make the change
6. **Verify:** Run tests and manual verification
7. **Report:** Report completion with evidence

---

## Open-Source Contribution and Attribution Policy

### Contribution Rules

**Allowed:**
- Bug fixes
- Feature implementations
- Documentation improvements
- Test additions
- Performance improvements

**Required:**
- Follow coding standards
- Add tests
- Update documentation
- Preserve attribution
- License contributions under Apache 2.0

### Attribution Requirements

**For All Contributions:**
- Preserve original copyright notices
- Include NOTICE file
- Acknowledge original creator

**For Derivative Projects:**
- Must preserve original attribution
- Must not claim original authorship
- Must distinguish modifications from original
- Must include NOTICE file

**Suggested Attribution:**
"Based on NexusAI — Original Creator: HASIBUL ONLY."

### Third-Party Dependencies

**Before Adding:**
- Check license compatibility with Apache 2.0
- Evaluate stability and maintenance
- Document the reason
- Update third-party license inventory

---

## Emergency Procedures

### If Something Goes Wrong

1. **Stop:** Stop making changes
2. **Revert:** Revert to last working state
3. **Investigate:** Check logs and error messages
4. **Document:** Document what happened
5. **Report:** Report the issue
6. **Request Help:** Ask for assistance if needed

### Breaking Changes

If a change breaks the system:
1. Immediately revert
2. Investigate root cause
3. Document the issue
4. Create a fix
5. Test thoroughly
6. Request review before reapplying

---

## Final Guidelines

### Before Reporting Work

1. **Read this handbook** - Understand the rules
2. **Read canonical docs** - Understand the architecture
3. **Check current implementation** - Understand what exists
4. **Make minimal changes** - Only what's necessary
5. **Test thoroughly** - Run all tests
6. **Document everything** - Update relevant docs
7. **Report honestly** - Actual status, not desired status

### After Reporting Work

1. **Provide evidence** - Test results, screenshots
2. **Document limitations** - What doesn't work
3. **Identify blockers** - What prevents completion
4. **Suggest next steps** - What should be done next
5. **Preserve attribution** - Original creator credit

---

**Original Creator:** HASIBUL ONLY  
**Project:** NexusAI - Independent Native AI Brain  
**License:** Apache License 2.0
