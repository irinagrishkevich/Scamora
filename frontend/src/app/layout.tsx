import type { Metadata } from "next";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: "Scamora — AI-защита от мошенников",
  description:
    "Проверка сообщений, ссылок, файлов и криптокошельков на признаки мошенничества.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ru" className="dark">
      <body>{children}</body>
    </html>
  );
}
