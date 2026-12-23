"use client";

import Link from "next/link";
import { Eye, EyeOff, Terminal } from "lucide-react";
import { useState } from "react";
import { request } from "@/lib/api";

function PasswordField({ confirm = false, signup, value, onChange }: {
  confirm?: boolean;
  signup: boolean;
  value: string;
  onChange: (value: string) => void;
}) {
  const [visible, setVisible] = useState(false);
  const id = confirm ? "confirmation" : "password";
  const label = confirm ? "Confirm password" : "Password";
  return (
    <div className="mt-4">
      <label htmlFor={id}>{label}</label>
      <div className="relative">
        <input id={id} name={id} required minLength={15} maxLength={256}
          style={{ paddingRight: 46 }} type={visible ? "text" : "password"}
          autoComplete={signup ? "new-password" : "current-password"}
          value={value} onChange={(event) => onChange(event.target.value)} />
        <button type="button" className="absolute right-2 bottom-2 text-violet-300"
          aria-label={(visible ? "Hide " : "Show ") + (confirm ? "password confirmation" : "password")}
          onClick={() => setVisible(!visible)}>
          {visible ? <EyeOff /> : <Eye />}
        </button>
      </div>
    </div>
  );
}

export default function AuthForm({ mode }: { mode: "login" | "signup" }) {
  const signup = mode === "signup";
  const [error, setError] = useState("");
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const mismatch = signup && confirmation !== "" && password !== confirmation;
  const strength = !password ? 0 : password.length < 15 || new Set(password).size < 6
    ? 1 : password.length >= 20 && new Set(password).size >= 10 ? 3 : 2;
  const [busy, setBusy] = useState(false);
  return (
    <div className="grid min-h-screen place-items-center p-5 bg-radial-[at_50%_20%] from-violet-950/50 to-transparent">
      <form className="w-full max-w-md rounded-3xl border border-[#273049] bg-[#101628] p-8 shadow-xl"
        onSubmit={async (event) => {
          event.preventDefault();
          if (signup && password !== confirmation) return;
          const email = new FormData(event.currentTarget).get("email");
          setBusy(true);
          setError("");
          try {
            await request("auth/" + mode, "POST", { email, password });
            window.location.replace("/");
          } catch (e) {
            setError(e instanceof Error ? e.message : "Please try again");
            setBusy(false);
          }
        }}>
        <Link href="/" className="brand"><span><Terminal /></span>DevTrack</Link>
        <h1>{signup ? "Create your account" : "Welcome back"}</h1>
        <p>{signup ? "Start a private developer workspace." : "Sign in to your workspace."}</p>
        <label className="block mt-6">Email<input required name="email" type="email" autoComplete="email" /></label>
        <PasswordField signup={signup} value={password} onChange={setPassword} />
        {signup && <>
          <div className="mt-2 flex gap-1" aria-hidden="true">
            {[1, 2, 3].map((level) => (
              <span key={level} className={"h-1 flex-1 rounded " + (level > strength
                ? "bg-slate-700" : ["", "bg-rose-400", "bg-amber-400", "bg-emerald-400"][strength])} />
            ))}
          </div>
          <p className="mt-2 text-sm" aria-live="polite">
            {strength > 0 && "Strength: " + ["", "Weak", "Fair", "Strong"][strength] + ". "}
            Use at least 15 characters.
          </p>
          <PasswordField confirm signup value={confirmation} onChange={setConfirmation} />
          {mismatch && <div role="alert" className="mt-2 text-rose-300">Passwords do not match.</div>}
        </>}
        {error && <div role="alert" className="text-rose-300">{error}</div>}
        <button className="primary w-full justify-center my-6" disabled={busy || mismatch}>
          {busy ? "Please wait..." : signup ? "Create account" : "Sign in"}
        </button>
        <div className="flex justify-between text-violet-300">
          <Link href={signup ? "/login" : "/signup"}>{signup ? "Sign in instead" : "Create account"}</Link>
          <Link href="/">Explore demo</Link>
        </div>
      </form>
    </div>
  );
}
