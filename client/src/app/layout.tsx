import { ReactNode } from 'react';
import '@/app/globals.css';

export const metadata = { title: 'Complex Timer' };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
