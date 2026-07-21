export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-4 px-6 text-center">
      <span className="rounded-full border border-border bg-muted px-3 py-1 text-xs text-muted-foreground">
        SaaS · AI Scam Detection
      </span>
      <h1 className="bg-gradient-to-b from-foreground to-muted-foreground bg-clip-text text-5xl font-semibold tracking-tight text-transparent">
        Scamora
      </h1>
      <p className="max-w-md text-muted-foreground">
        AI-помощник по выявлению мошенников. Лендинг и кабинет — на этапе 7.
      </p>
    </main>
  );
}
