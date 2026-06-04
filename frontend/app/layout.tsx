import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Arabic Academic AI Formatter',
  description: 'Correction, structuration et export PDF/DOCX pour textes arabes.'
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
