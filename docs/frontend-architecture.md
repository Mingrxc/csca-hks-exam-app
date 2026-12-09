# Frontend Architecture

## Source of truth

The active uni-app application lives entirely under `client/src`:

- `App.vue` owns application lifecycle behavior.
- `main.js` registers page visibility hooks for account prompts. Each registered page except login mounts `SessionPrompts` with its route; cached hidden pages cannot acknowledge a display.
- `pages.json` is the only page and navigation manifest.
- `api/client.ts` is the only HTTP and download transport.
- `.env.*.local` selects one API endpoint for the current environment.

Pages and features must not call `uni.request` or concatenate the API base URL directly.

## Layers

```text
pages/          Route entry and view composition
features/       Domain API definitions and page-scoped query composables
stores/         Cross-page durable application state
components/     Reusable visual building blocks
shared/         Domain-neutral composables and UI utilities
api/            Transport and backend contract mapping
types/          Product-facing shared types
constants/      Stable product options and labels
i18n/           Reactive interface language, messages and native navigation updates
styles/         Global design tokens and foundations
```

Dependencies point downward. Shared code cannot import pages or feature-specific code. A feature may use the transport, contracts, shared utilities, and stores, but one feature should not reach into another feature's internal composable.

## State ownership

- Pinia stores hold state that must survive page changes or app lifecycle transitions. The user store owns authentication and selected exams. The exam store owns the active paper and its recoverable progress.
- Profile edits `userStore.selectedExams`. `useExamNavigation` asks which exam to practice when there are zero or two goals and keeps the stored goals when choosing a session. Active paper recovery retains its original exam type.
- Feature composables own page-scoped server state such as loading, error, empty, and loaded data.
- Pages compose views and navigation. They do not implement authentication, raw networking, or reusable request-state machinery.
- Components receive data through props and emit user intent; they do not fetch server data.
- `SessionPrompts` is the account prompt entry point: it delegates announcement coordination to `features/user/sessionPrompts.ts` and saves a nickname through the existing user API. Its render acknowledgement is separate from either announcement button.

## Interface language (2026-10-26)

The profile page offers Simplified Chinese / English without requiring login. `i18n/index.ts` keeps a reactive locale and a local `app_language_v1` preference; first launch follows WeChat language, and an explicit choice takes priority. `i18n/page.ts` updates the active native navigation title and four native tabs (Home, Practice, AI Chat, Me), and refreshes cached pages when shown. A locale change does not navigate or reset practice or feedback state.

Translate interface copy and common taxonomy labels at display time with `t()`, keeping raw filter values and API identifiers stable. Keep original question material, detailed bank knowledge points, scoring text, user content and announcement titles/bodies unchanged. Native prompts use `i18n/ui.ts`, which preserves editable user text. See [interface-language.md](interface-language.md).

CSCA question language is selected independently in the answer and wrong-question retry pages. `useQuestionLanguage.ts` selects a supplied English variant or falls back to Chinese without mutating answers, identity or timing. The exam snapshot stores the selection; both languages obey the server's solution visibility rules.

## Active exam recovery

`useExamStore` writes an account-scoped `exam_active_progress_v3_<userId>` snapshot after meaningful changes and when the app enters the background. The snapshot includes:

- paper identity, configuration, and the redacted question payload;
- current question and selected answers;
- successfully submitted questions and known correctness in practice mode;
- selected wrong reasons and accumulated per-question time;
- the absolute paper start time.

Snapshots expire after seven days. Finishing or resetting a paper removes the snapshot. Starting a new paper requires confirmation when unfinished progress exists. Exam countdowns use an absolute deadline so suspended timers catch up after background resume.

The snapshot only contains fields already delivered to the client. Both modes start with redacted solutions. Practice merges the solution returned by a successful submission; exam solutions appear only in results.

## Shared UI states

`AppState` supplies consistent loading, empty, and retryable error presentation. `confirmAction` supplies promise-based confirmation. `QuestionItem`, `AnswerCard`, and `CountdownBar` cover question display, answer navigation, and timed progress.

New screens should reuse these foundations before adding page-local variants.

## Design tokens

Global `--app-*` tokens in `styles/app.scss` are the source of truth for:

- semantic colors and surfaces;
- typography scale;
- spacing scale;
- radius scale;
- elevation shadows;
- success, warning, and danger states.

Page styles may define layout, but should not introduce a second brand palette or arbitrary replacements for existing token values.

### Approved visual baseline (2026-10-11)

- Background `#F7F1E8`, card surface `#FFFAF3`, primary terracotta `#B86B4B`, charcoal text `#2F2926`, and sage accent `#7E9A80`.
- Use quiet solid surfaces, light borders and shadows, readable sans-serif text, and serif accents for dashboard numbers.
- Keep the native navigation and four tabs: 首页、刷题、AI问答、我的.
- Home prioritizes the current week's check-ins, the resume or start action, and study metrics.
- Display HSK in UI text through `getExamLabel` / `getPaperTitle`; preserve the existing `HKS` backend identifier.
- `AppState` supports `compact` for inline cards. Failed data requests should expose retry, not fabricate zero metrics or successful empty lists.
- The [AI page](../client/src/pages/ai/README.md) requires explicit login. Device history is isolated by user ID, legacy unowned caches are ignored, and late responses are discarded after account changes. Question prefill is consumed once and never auto-sent. Failed requests preserve the draft without adding placeholder assistant messages.
- Vite uses the already available esbuild minifier, so local builds do not require the absent optional terser package.

## Adding a feature

1. Add the backend contract or mapping in `api/contracts.ts`.
2. Add domain calls in `features/<domain>/api.ts` using `api/client.ts`.
3. Put reusable page-query behavior in a feature composable using `useAsyncState`.
4. Use Pinia only if state must cross routes or survive app background/resume.
5. Compose the page from shared components and design tokens.
6. Build `mp-weixin` and verify loading, empty, error, retry, background, and resume behavior.

## New bank UI (2026-10-22)

Catalog data drives version, level, subject, module and knowledge-point controls. Oral and oral-translation tasks are deferred. QuestionItem supports audio lifecycle, image stems/options, written drafts, explicit submission and self-review. API media paths resolve through the configured API origin. Result pages reuse QuestionItem for complete material and solution review. Objective accuracy and self-assessed scores are displayed independently.

## Profile support pages (1.5.1)

Profile links to a private text-feedback form and a dedicated About page. About contains only the brand icon/name/version/introduction, announcements and the official privacy-guide link. It does not add contact, feedback or applicability notices.

Feedback drafts and idempotency keys are scoped to the current user; retry/reopen preserves the key, editing changes it, and success clears the draft. Native textarea/button controls retain input on failures and prevent duplicate submission. The success state scrolls back to the top after rendering.

Announcements use public paginated API calls with explicit loading/empty/error/retry states and text-only detail rendering. The existing admin page can edit versioned drafts and publish/withdraw them. `APP_VERSION` reads manifest.versionName so About and feedback metadata match the build.

The privacy link invokes `wx.openPrivacyContract` only on WeChat and shows an appropriate fallback elsewhere; no custom privacy-authorization flow is introduced. See [release-1.5.1.md](release-1.5.1.md).

## V1.5.4 authentication

Public tabs browse without sign-in. `shared/auth/session` tracks token, verified user ID and session generation. `shared/auth/navigation` owns the login prompt and pending destination. Registered pages go through the login page to call the user store login action. App launch validates an existing token. API responses from earlier sessions are discarded. AuthFrame guards private pages. The user store shares profile data, and practice snapshots and preferences are scoped by internal user ID. See [the login release](release-1.5.4.md) for migration and avatar storage.

## Management (1.5.5 trial)

The user store exposes verified isAdmin/isOwner flags derived from the server profile. Ordinary users see no management entry. useAdminPage refreshes permissions before fetching management data, gates writes to the owner, and discards private results after account/role changes or overlapping refreshes. AdminFrame hides unavailable content. Management data stays in memory; end-user text is not translated. Existing content management is shared with viewers but its editor/actions require the owner.
