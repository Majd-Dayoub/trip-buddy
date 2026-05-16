import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Trip Buddy",
  description: "Generate a simple day-by-day travel itinerary.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
