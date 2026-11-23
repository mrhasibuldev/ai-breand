# NexusAI Homepage-to-Chat Navigation Bug Investigation

**Date:** 2026-11-22  
**Status:** CRITICAL BUG - Investigation in Progress

## Bug Summary
Homepage-to-Chat navigation is completely broken. When user clicks Send on Homepage, the page stays on Homepage instead of navigating to Chat.

## Investigation Steps Taken
1. Added logging to MainContent.tsx handleSubmit
2. Added logging to page.tsx handleNavChange
3. Added logging to MainContent.tsx activeNav effect
4. Ran Playwright test
5. Logs not visible in test output

## Current Hypothesis
The React state update chain is broken:
- MainContent calls `onNavChange('chat')`
- page.tsx calls `setActiveNav(nav)`
- But the component is not re-rendering with the new state

## Next Steps
Need to check browser console directly to see if logs appear, and verify if the state update is actually happening or if there's an error preventing it.

## Files Modified
- apps/web/app/components/MainContent.tsx
- apps/web/app/page.tsx
- tests/browser/homepage-chat-verification.spec.ts
