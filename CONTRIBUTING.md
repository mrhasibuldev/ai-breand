# Contributing to NexusAI

Thank you for your interest in contributing to NexusAI!

**Original Project:** NexusAI  
**Original Creator:** HASIBUL ONLY  
**Repository:** https://github.com/mrhasibuldev/ai-breand  
**License:** Apache License 2.0

---

## How to Contribute

### Reporting Bugs

1. Check existing issues first
2. Create a new issue with:
   - Clear title
   - Detailed description
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment details (OS, Node.js version, etc.)
   - Relevant logs or screenshots

### Proposing Features

1. Check existing issues and feature requests
2. Create a new issue with:
   - Clear feature description
   - Use case
   - Proposed implementation approach
   - Potential impact on existing systems
   - Alternative approaches considered

### Submitting Pull Requests

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Update documentation
6. Ensure all tests pass
7. Submit a pull request with:
   - Clear description of changes
   - Reference to related issues
   - Testing evidence
   - Documentation updates

---

## Coding Standards

### General Guidelines

- Follow existing code style
- Use TypeScript for new code
- Add JSDoc comments for public APIs
- Keep functions focused and small
- Use meaningful variable names
- Avoid magic numbers and strings

### Python (ML Service)

- Follow PEP 8
- Use type hints
- Add docstrings
- Keep functions under 50 lines when possible
- Use descriptive variable names

### TypeScript (Frontend/Backend)

- Use strict mode
- Avoid `any` types
- Use interfaces for data structures
- Use enums for fixed sets of values
- Add JSDoc for public functions

---

## Testing Requirements

### Before Submitting

1. Run all tests: `pnpm test`
2. Run foundation tests: `pnpm test:foundation`
3. Run keyboard tests: `pnpm test:keyboard`
4. Run type checking: `pnpm typecheck`
5. Run linting: `pnpm lint`
6. Run formatting check: `pnpm format:check`

### Test Coverage

- Add tests for new features
- Ensure all tests pass
- Aim for meaningful test coverage
- Test both happy path and error cases

---

## Documentation Standards

### When to Update Documentation

- Adding new features
- Changing existing behavior
- Modifying architecture
- Adding new packages
- Changing configuration

### Documentation Style

- Use clear, concise language
- Include code examples
- Add diagrams where helpful
- Keep documentation up to date
- Use consistent formatting

---

## Security Reporting

If you discover a security vulnerability:

1. Do not create a public issue
2. Email security details to the project maintainer
3. Provide detailed information about the vulnerability
4. Allow time for the issue to be addressed
5. Follow responsible disclosure practices

---

## Contributor Attribution

Your contributions will be acknowledged in:
- Git commit history
- Release notes (if significant)
- Contributor list (if applicable)

### Copyright

By contributing to NexusAI, you agree that your contributions will be licensed under the Apache License 2.0.

---

## Third-Party Dependencies

### Adding New Dependencies

1. Check if existing dependency can be used
2. Evaluate license compatibility
3. Prefer stable, well-maintained packages
4. Document the reason for the new dependency
5. Update relevant documentation

### License Review

- Ensure license is compatible with Apache 2.0
- Document any special requirements
- Add to third-party license inventory if needed

---

## Model and Dataset Guidelines

### Model Checkpoints

- Do not modify existing checkpoints
- Use versioned checkpoint directories
- Document checkpoint sources and training runs
- Preserve SHA-256 checksums
- Do not include training data in repository

### Datasets

- Do not commit dataset files to repository
- Use out-of-band distribution for large datasets
- Document dataset sources and licenses
- Include manifests and checksums
- Verify licensing before distribution

---

## Release and Versioning

### Versioning

- Follow semantic versioning (MAJOR.MINOR.PATCH)
- MAJOR: Breaking changes
- MINOR: New features, backward compatible
- PATCH: Bug fixes, backward compatible

### Release Process

1. Update version numbers
2. Update CHANGELOG
3. Tag release in Git
4. Create GitHub release
5. Update documentation

---

## Code of Conduct

### Our Pledge

- Be respectful and inclusive
- Welcome diverse perspectives
- Focus on what is best for the community
- Show empathy towards other community members

### Our Standards

- Use welcoming and inclusive language
- Be respectful of differing viewpoints
- Accept constructive criticism
- Focus on what is best for the community

---

## Questions?

Feel free to:
- Open an issue for questions
- Ask in discussions (if enabled)
- Contact maintainers directly

---

**Original Creator:** HASIBUL ONLY  
**Project:** NexusAI - Independent Native AI Brain  
**License:** Apache License 2.0
