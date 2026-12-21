'use client'; // needed for useEffect/useState hooks

import React, { useEffect } from 'react';
import { fetchHello } from '@/api';

export default function Home() {
  const [message, setMessage] = React.useState<string>('');
  const [error, setError] = React.useState<string | null>(null);

  useEffect(() => {
    console.log('calling useEffect');
    fetchHello()
      .then((data: { message: string }) => {
        console.log('data - ', data);
        setMessage(data.message);
        // setError('BLAM!');
      })
      .catch((err: unknown) => {
        const message = err instanceof Error ? err?.message : 'Unknown error';
        setError(message);
      });
  }, []);

  return (
    <main className="mx-auto max-w-xl p-6 font-sans">
      <h1 className="text-2xl font-bold">Next.js + TS + Flask in Docker</h1>
      {error ? (
        <p className="mt-4 text-red-900">{error}</p>
      ) : (
        <p className="mt-4 text-blue-950">{message}</p>
      )}
    </main>
  );
}
