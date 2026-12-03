/* Optional chat against an OpenAI-compatible endpoint. Key lives in memory only (useLive); nothing persisted. */
export interface ChatMsg {
  role: "system" | "user" | "assistant";
  content: string;
}

export interface LiveConfig {
  apiKey: string;
  baseUrl: string;
  model: string;
}

export async function chatComplete(cfg: LiveConfig, messages: ChatMsg[], fetcher: typeof fetch = fetch): Promise<string> {
  if (!cfg.apiKey) throw new Error("No API key set (Settings).");
  const res = await fetcher(`${cfg.baseUrl.replace(/\/$/, "")}/chat/completions`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${cfg.apiKey}` },
    body: JSON.stringify({ model: cfg.model, temperature: 0.2, max_tokens: 240, messages }),
  });
  if (!res.ok) throw new Error(`LLM HTTP ${res.status}`);
  const data = (await res.json()) as { choices?: { message?: { content?: string } }[] };
  const text = data.choices?.[0]?.message?.content;
  if (typeof text !== "string") throw new Error("LLM response missing content");
  return text.trim();
}
