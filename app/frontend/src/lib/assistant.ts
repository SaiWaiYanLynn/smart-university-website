const MINIMUM_THINKING_MS = 800

export async function withThinkingTime<T>(request: () => Promise<T>): Promise<T> {
  const started = performance.now()
  const result = await request()
  const remaining = MINIMUM_THINKING_MS - (performance.now() - started)
  if (remaining > 0) await new Promise<void>((resolve) => window.setTimeout(resolve, remaining))
  return result
}
