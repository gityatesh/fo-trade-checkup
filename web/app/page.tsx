"use client"; //lets this page run code in visitors browser

import { useEffect, useState } from "react";

//this is my api address
const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// it works like ->dict[str,str]
type HealthReply = {
  status : string;
  message: string;
}

//asking for api
export default function Home() {
  const [text, setText] = useState("Checking the API...");

  useEffect(() => {
    async function checkApi() {
      try {
        const response = await fetch(`${API_URL}/health`);
        if (!response.ok) {
          throw new Error(`The API replied with ${response.status}`);
        }
        const reply: HealthReply = await response.json();
        setText(`API says: ${reply.message}`);
      } catch {
        setText("Could not reach the API. Is it running?");
      }
    }

    checkApi();
  }, []);

//this is what the visitor sees
  return (
    <main className="mx-auto max-w-xl p-8">
      <h1 className="text-3xl font-bold">F&O Trade Check-up</h1>
      <p className="mt-2">See your risk before you place an options trade.</p>
      <p className="mt-6 rounded border p-4">{text}</p>
    </main>
  );
}