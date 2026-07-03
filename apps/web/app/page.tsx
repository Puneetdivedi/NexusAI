"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { login, startWorkflow, type WorkflowRunView } from "@/lib/api";

export default function ConsolePage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const [run, setRun] = useState<WorkflowRunView | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleLogin() {
    setError(null);
    try {
      const result = await login(email, password);
      setToken(result.access_token);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleRunResearch() {
    if (!token) return;
    setError(null);
    try {
      const result = await startWorkflow(token, crypto.randomUUID(), "research", {
        query: "the outlook for solid-state batteries",
      });
      setRun(result);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">NexusAI Console</h1>

      {!token ? (
        <section className="space-y-3 rounded-lg border border-border p-5">
          <h2 className="font-medium">Sign in</h2>
          <input
            className="w-full rounded-md border border-border px-3 py-2 text-sm"
            placeholder="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          <input
            className="w-full rounded-md border border-border px-3 py-2 text-sm"
            placeholder="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <Button onClick={handleLogin}>Sign in</Button>
        </section>
      ) : (
        <section className="space-y-3 rounded-lg border border-border p-5">
          <h2 className="font-medium">Run a workflow</h2>
          <Button onClick={handleRunResearch}>Start research run</Button>
          {run && (
            <pre className="overflow-x-auto rounded-md bg-muted p-3 text-xs">
              {JSON.stringify(run, null, 2)}
            </pre>
          )}
        </section>
      )}

      {error && <p className="text-sm text-red-600">Error: {error}</p>}
    </div>
  );
}
