# Anyskill MVP Build Plan

## Goal

Ship a mobile-first learning product for the Sarvam hackathon without building authentication, deployment, database plumbing, or Sarvam integrations from scratch.

The product is inspired by fast, progressive onboarding flows such as Cal AI, but uses original Anyskill copy, design, curriculum, and code. Do not copy proprietary Cal AI screens, branding, assets, or source code.

## Main repository

Build everything in the existing public repository:

https://github.com/Emmanuel-devlab/Anyskill

Do not create a second hackathon repository. Keep `.env` and `.env.local` ignored.

## Stack

- Next.js App Router and TypeScript
- Tailwind CSS and shadcn/ui-style components for mobile-first UI
- Clerk for sign-up, sign-in, sessions, and user controls
- Neon Postgres for the database
- Drizzle ORM for schema and queries
- Sarvam official SDK/API through server-side route handlers
- Vercel for deployment and preview URLs
- Vitest or the repository's available test runner for unit tests

## Repositories and references

### Use as the implementation base

- `Emmanuel-devlab/Anyskill`: the only application repository.

### Use as references or selectively adapt

- [Clerk Next.js App Router starter](https://github.com/clerk/clerk-nextjs-demo-app-router)
  - Use its Clerk wiring and prebuilt auth approach.
  - Do not keep its demo branding or pages.
- [Sarvam AI Cookbook](https://github.com/sarvamai/sarvam-ai-cookbook)
  - Use the chat, speech-to-text, text-to-speech, translation, and regional tutor examples.
  - It is Apache-2.0 licensed; preserve required attribution if code is adapted.
- [Sarvam AI SDK provider](https://github.com/sarvamai/sarvam-ai-sdk)
  - Optional reference only if the app uses the Vercel AI SDK.

### Do not use as the application base

- `sarvam-mcp`: it is an MCP server, not a learning-app foundation.
- Random learning apps: they may have incompatible licenses, copied designs, or unrelated architecture.
- Proprietary Cal AI code or UI: use only the general onboarding pattern as product inspiration.

If a reference repository is cloned locally, keep it outside `Anyskill`, for example:

```powershell
cd "C:\Users\EMMANUEL"
git clone https://github.com/clerk/clerk-nextjs-demo-app-router.git references\clerk-nextjs-demo-app-router
git clone https://github.com/sarvamai/sarvam-ai-cookbook.git references\sarvam-ai-cookbook
```

Do not merge an entire reference repository into the product. Copy or adapt only the smallest required pieces and record attribution in `README.md`.

## Onboarding experience

Use one focused question per mobile screen or card, with a visible progress indicator. Avoid one long form.

### Onboarding sequence

1. Welcome: “Pick a skill. We will turn it into a daily plan.”
2. Choose a skill category.
3. Enter the exact skill to learn.
4. Enter the concrete outcome the learner wants.
5. Select current level: beginner, intermediate, advanced.
6. Select duration: 7, 14, or 30 days.
7. Select daily time: 5, 10, 15, 20, 30, 45, or 60 minutes.
8. Select pace: relaxed, balanced, or intensive.
9. Select language: English or Telugu-English for the MVP.
10. Select learning mode: text, voice, hands-on, or mixed.
11. Show a summary card and allow editing.
12. Generate the roadmap.
13. Show the plan preview with a clear “Start Day 1” action.

### Onboarding rules

- Preserve answers when navigating backward.
- Validate every field on the server.
- If the goal is too broad or unrealistic, suggest a bounded milestone and ask for confirmation.
- Do not generate a second journey on refresh or retry; use an idempotency key.
- Show progress, loading, retry, and failure states.
- Keep the app usable with text when voice is unavailable.

## Initial skill catalog

Use one generic learning engine with configurable presets, not eight separate applications.

1. Coding and Python
2. Communication and interview practice
3. Finance basics and budgeting education
4. Drawing and visual design
5. Digital marketing
6. English and Telugu-English communication
7. Data analysis
8. Productivity and time management

Each preset contains:

- Display name and description
- Example goals
- Suggested lesson style
- Suggested exercise types
- Language guidance
- Safety notes

Finance must remain educational. Do not provide personalized investment, legal, medical, or other regulated professional advice.

## Sarvam model plan

Use adapters so model IDs can be changed through environment variables without changing product code.

### P0 models

- `sarvam-105b`: curriculum, roadmap, lesson, exercise, and rubric generation.
- `sarvam-105b-conversations`: contextual tutor replies.

Use V2 Chat Completions for new integrations. Validate every structured response with Zod before saving it.

### P1 models

- `saaras:v4`: explicit push-to-talk speech-to-text.
- `bulbul:v4-flash`: optional read-aloud response.
- `mayura:v1`: explicit translation or localization.
- `sarvam-prism`: advance, practice, or revise recommendation.

Do not assume access to Bulbul v4 Pro beta. Use it only if the participant account and chosen hackathon track explicitly provide access.

Do not force every model into every request. The live demo should use reliable, meaningful model roles and graceful fallbacks.

## Application architecture

```text
Browser / mobile UI
        |
        v
Next.js Server Actions and Route Handlers
        |
        +--> Clerk session validation
        +--> Drizzle queries to Neon Postgres
        +--> Sarvam server-side adapters
        |
        v
Vercel deployment
```

The browser must never receive `CLERK_SECRET_KEY`, `SARVAM_API_KEY`, or a database connection string.

## Database schema

Create migrations for these tables:

- `profiles`: Clerk user ID, locale, timezone, created time.
- `skill_presets`: catalog data and safety guidance.
- `journeys`: user ID, skill, goal, level, duration, daily minutes, pace, language, status, version.
- `journey_days`: journey ID, day number, title, objective, minutes, state.
- `lessons`: day ID, version, structured lesson JSON, model, status, created time.
- `exercises`: lesson ID, type, public question payload, private answer or rubric, XP.
- `attempts`: user ID, exercise ID, response, score, feedback, timestamps.
- `progress_events`: user ID, journey ID, day ID, event key, XP delta, timestamp.
- `tutor_messages`: user ID, day ID, role, content, timestamp.
- `recommendations`: day ID, action, confidence, source, timestamp.
- `voice_transcripts`: user ID, day ID, transcript, language, timestamp.

Rules:

- Use Clerk's user ID as the application ownership key.
- Check ownership on every user-owned query and mutation.
- Store timestamps in UTC and store the user's timezone separately.
- Award XP through an idempotent event ledger.
- Never send answer keys or grading rubrics to the browser before submission.
- Minimize or delete raw audio; store transcript only with consent.

## API routes

Implement in this order:

1. `POST /api/journeys`
   - Validate onboarding data.
   - Generate a structured roadmap with `sarvam-105b`.
   - Validate day count and day ordering.
   - Save the journey and days in one transaction.
2. `GET /api/journeys`
   - List the signed-in user's journeys.
3. `GET /api/journeys/[id]`
   - Return the journey only if it belongs to the signed-in user.
4. `GET /api/journeys/[id]/days/[day]`
   - Generate or load a cached lesson.
5. `POST /api/attempts`
   - Grade objective answers deterministically.
   - Use `sarvam-105b` with a rubric for open answers.
6. `POST /api/days/[id]/complete`
   - Enforce completion rules.
   - Award XP once.
   - Unlock the next day.
7. `POST /api/tutor/messages`
   - Send compact current-lesson context to `sarvam-105b-conversations`.
8. `POST /api/voice/transcribe`
   - Send explicit user-recorded audio to Saaras.
9. `POST /api/voice/synthesize`
   - Send approved text to Bulbul.
10. `POST /api/recommendations`
    - Use deterministic learning signals first.
    - Use Prism only as an additional recommendation, never as the hard completion authority.
11. `GET /api/dashboard`
    - Return active journey, today's mission, progress, XP, streak, and recovery state.

## Screens to ship

Build only these screens for the MVP:

1. Landing and welcome.
2. Clerk sign-in/sign-up using Clerk's prebuilt components.
3. Progressive onboarding.
4. Plan preview.
5. Dashboard.
6. Roadmap.
7. Day 1 lesson.
8. Exercise and feedback.
9. Text tutor drawer.
10. Settings for language, time, and pace.

Add voice controls after the text journey works.

## Implementation sequence

### Step 0 — Audit and setup

1. Preserve the existing GitHub repository and Sarvam smoke test.
2. Scaffold Next.js App Router in the current repository.
3. Add Clerk using the official starter/CLI, not custom authentication.
4. Add Neon Postgres and Drizzle.
5. Add environment variable names without committing values.
6. Add a health route and database connection check.
7. Add the first migration.

### Step 1 — Onboarding

1. Build the mobile-first question flow.
2. Add validation and back navigation.
3. Store onboarding state in the client until confirmation.
4. Submit to `POST /api/journeys`.
5. Add loading, timeout, retry, and failure states.

### Step 2 — Roadmap and Day 1

1. Define the Zod journey schema.
2. Generate a roadmap with `sarvam-105b`.
3. Persist the roadmap.
4. Generate only Day 1 initially.
5. Render objective, explanation, example, and exercises.

### Step 3 — Exercises and progress

1. Add MCQ grading without an AI call.
2. Add short-answer grading with a rubric.
3. Add hints and retries.
4. Add XP event idempotency.
5. Unlock Day 2 after the completion threshold.
6. Verify persistence after refresh.

### Step 4 — Tutor

1. Add tutor drawer to the lesson screen.
2. Send only the current lesson and compact conversation context.
3. Give hints before full solutions when appropriate.
4. Add clear AI disclosure.

### Step 5 — Voice and language

1. Add explicit push-to-talk recording.
2. Transcribe with Saaras.
3. Let the user edit the transcript.
4. Send the transcript to the tutor.
5. Add optional Bulbul read-aloud.
6. Add Telugu-English test content.

### Step 6 — Polish and deployment

1. Add responsive states at 360px and desktop widths.
2. Add keyboard navigation, focus states, labels, contrast, and captions.
3. Add rate limits and input length limits.
4. Add safe Markdown rendering.
5. Add error tracking and redacted model request logs.
6. Deploy a preview to Vercel.
7. Add production environment variables in Vercel.
8. Test the complete deployed flow.

## Environment variables

Use local `.env.local` and Vercel Environment Variables. Never commit values.

```text
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=
CLERK_SECRET_KEY=
DATABASE_URL=
SARVAM_API_KEY=
SARVAM_CURRICULUM_MODEL=sarvam-105b
SARVAM_TUTOR_MODEL=sarvam-105b-conversations
SARVAM_STT_MODEL=saaras:v4
SARVAM_TTS_MODEL=bulbul:v4-flash
SARVAM_TRANSLATION_MODEL=mayura:v1
SARVAM_DECISION_MODEL=sarvam-prism
```

Only the Clerk publishable key may be used in browser-facing configuration. All other values stay server-side.

## Testing gates

Before adding another feature, verify:

- A valid onboarding submission creates exactly the requested number of days.
- Invalid goals and durations are rejected inline.
- Refreshing does not create a duplicate journey.
- Day completion awards XP once.
- A second user's journey cannot be read.
- A malformed Sarvam response shows a retry state and does not save fake content.
- Tutor context is limited to the current lesson.
- Microphone denial leaves text tutor usable.
- No secret appears in source, logs, browser output, or Git history.

## Hackathon delivery

1. Keep the GitHub repository public.
2. Commit real progress each build day.
3. Send the public repo URL in Sarvam's leaderboard update form using the registered email.
4. Add a live link or demo video when the core journey works.
5. Add a README with setup steps, architecture, environment variables, model usage, and attribution.
6. Record a 90–150 second demo:
   - choose Python;
   - create a 7-day plan;
   - open Day 1;
   - complete an exercise;
   - show feedback and XP;
   - ask the tutor a contextual question;
   - show a second skill generating a different plan.
7. Submit the final project before the hackathon deadline and follow final-submission instructions in Discord.

## Research references

- [Sarvam Year-End Hackathon rules](https://www.sarvam.ai/year-end-hackathon)
- [Sarvam model IDs](https://docs.sarvam.ai/api/getting-started/models)
- [Sarvam Chat Completions](https://docs.sarvam.ai/api/token-factory/chat-completions)
- [Sarvam AI Cookbook](https://github.com/sarvamai/sarvam-ai-cookbook)
- [Clerk Next.js quickstart](https://clerk.com/docs/nextjs/getting-started/quickstart)
- [Clerk Next.js starter](https://github.com/clerk/clerk-nextjs-demo-app-router)
- [Neon full-stack Next.js quickstart](https://neon.com/docs/get-started/full-backend-quickstart)
- [Vercel Git deployments](https://vercel.com/docs/git)

