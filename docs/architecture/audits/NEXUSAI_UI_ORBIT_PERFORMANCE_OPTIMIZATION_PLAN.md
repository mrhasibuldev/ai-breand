# NexusAI UI Redesign, Orbit & Performance Optimization - Implementation Plan

**Date:** 2026-11-22
**Type:** Implementation Plan
**Status:** READY

---

## 1. Current Repository Baseline

**Git Status:**
- Modified Files: 937 files (pre-existing work)
- Untracked Files: 81 files (pre-existing work)
- Branch: main
- Commits: 0 local commits ahead

**Running Services:**
- Web: http://localhost:3000
- API: http://127.0.0.1:4000
- ML: http://127.0.0.1:8000
- Worker: Running

**Previous Implementation Status:**
- VoiceSessionManager: Integrated
- Developer Workspace: Implemented in Sidebar
- Live Voice: Implemented in ChatInterface
- TypeScript Build: SUCCESS
- Automated Tests: 203/203 PASSED

---

## 2. Safe Recovery Plan

**No destructive Git operations:**
- No git reset --hard
- No git clean -fd
- No git restore .
- No commits without authorization
- No pushes without authorization

**Recovery Commands (if needed):**
```bash
# To view all changes (read-only)
git status

# To see specific file changes (read-only)
git diff <file>

# Recovery will be done manually by reverting specific files if needed
```

**Existing Work Preservation:**
- All 937 modified files will be preserved
- All 81 untracked files will be preserved
- Only files within the authorized scope will be modified

---

## 3. Implementation Tasks

### Task 1: Developer Navigation Relocation
**Current:** Developer in Sidebar NAV_ITEMS
**Target:** Developer in Profile Menu (near Settings)
**Files to Modify:**
- apps/web/app/components/Sidebar.tsx (remove Developer from NAV_ITEMS)
- apps/web/app/page.tsx (add Developer to Profile Menu)

### Task 2: Developer Workspace UI Redesign
**Current:** Basic component layout
**Target:** Professional Facebook-inspired clean design
**Files to Modify:**
- apps/web/app/components/DeveloperWorkspace.tsx
- apps/web/app/components/DeveloperOverview.tsx
- apps/web/app/components/MyModels.tsx
- apps/web/app/components/ModelPlayground.tsx
- apps/web/app/globals.css (add developer-specific styles)

### Task 3: Orbit Rename and Icon
**Current:** Live Voice with unknown icon
**Target:** Orbit with cosmic orbit icon
**Files to Modify:**
- apps/web/app/components/LiveVoiceButton.tsx (rename to OrbitButton, change icon)
- apps/web/app/components/Sidebar.tsx (add Orbit entry with cosmic icon)
- apps/web/app/components/ChatInterface.tsx (update to use OrbitButton)

### Task 4: Remove Mute/Speaker from Normal Chat
**Current:** VoiceControl in ChatInterface
**Target:** Remove VoiceControl from normal chat
**Files to Modify:**
- apps/web/app/components/ChatInterface.tsx (remove VoiceControl)

### Task 5: Full-Screen Orbit Interface
**Current:** VoiceSessionOverlay (overlay mode)
**Target:** Full-screen immersive cosmic experience
**Files to Modify:**
- apps/web/app/components/VoiceSessionOverlay.tsx (redesign as full-screen)
- apps/web/app/components/UniverseCanvas.tsx (enhance for full-screen)
- apps/web/app/globals.css (add Orbit full-screen styles)

### Task 6: Orbit Audio Controls
**Current:** Basic session controls
**Target:** Mute, Speaker, End Session controls in Orbit only
**Files to Modify:**
- apps/web/app/components/VoiceSessionOverlay.tsx (add audio controls)

### Task 7: Performance Optimization
**Current:** Slow refresh reported
**Target:** Diagnose and fix bottlenecks
**Files to Inspect:**
- apps/web/app/page.tsx (initial load)
- apps/web/lib/backend-conversation.ts (conversation loading)
- apps/web/lib/backend-auth.ts (auth restoration)
- apps/api/src/routes/conversations.ts (API response time)

### Task 8: AI Connectivity Verification
**Current:** Historical fetch failure
**Target:** Verify complete pipeline
**Tests:**
- API to ML service connectivity
- Model loading
- Real inference
- Response persistence

### Task 9: Browser Testing
**Current:** Not performed
**Target:** Desktop and mobile verification
**Tests:**
- All new UI components
- Orbit full-screen experience
- Developer Workspace
- Performance measurements
- Console errors
- Network failures

---

## 4. Implementation Order

1. Create recovery plan ✓
2. Move Developer to Profile Menu
3. Redesign Developer Workspace UI
4. Rename Live Voice to Orbit with cosmic icon
5. Remove VoiceControl from normal Chat
6. Redesign Orbit as full-screen experience
7. Add audio controls to Orbit
8. Diagnose performance bottlenecks
9. Verify AI connectivity
10. Browser testing
11. Final report

---

## 5. Authorization Scope

**AUTHORIZED:**
- UI redesign and restructuring
- Component renaming and reorganization
- CSS style improvements
- Performance optimization
- Browser testing
- Final reporting

**NOT AUTHORIZED:**
- Database schema changes
- Database migrations
- Destructive data changes
- External AI dependencies
- Large model downloads
- Git commits/pushes
- API Platform implementation (design only)

---

**Plan Status:** READY FOR IMPLEMENTATION
