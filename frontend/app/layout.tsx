import "./globals.css";
import Shell from "@/components/shell";

export const metadata = { title: "AuthorFlow AI", description: "Author discovery and outreach" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body><Shell>{children}</Shell></body>
    </html>
  );
}
