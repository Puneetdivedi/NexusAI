# NexusAI Console (frontend)

Next.js (App Router) + TypeScript + Tailwind + shadcn-style UI. A minimal operations
console: sign in and start a workflow run against the NexusAI API.

```bash
cd apps/web
npm install
npm run dev      # http://localhost:3000, proxies /api -> NEXUS_API_URL (default :8000)
```

Set `NEXUS_API_URL` to point at a non-local backend. `npm run typecheck` runs `tsc`.
