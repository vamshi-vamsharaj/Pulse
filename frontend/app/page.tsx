import { Activity, ArrowRight, Bell, ShieldCheck, Zap } from "lucide-react";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

const FEATURES = [
  {
    icon: Bell,
    title: "Real-time alerts",
    description: "Get notified the moment BTC, ETH, or any tracked asset crosses your target.",
  },
  {
    icon: Zap,
    title: "30-second evaluation",
    description: "A background evaluator checks live prices against every active alert continuously.",
  },
  {
    icon: ShieldCheck,
    title: "Secure by default",
    description: "JWT-authenticated APIs, httpOnly token storage, and role-based access control.",
  },
];

export default function LandingPage() {
  return (
    <div className="flex min-h-screen flex-col bg-background">
      <header className="flex h-16 items-center justify-between px-6 lg:px-12">
        <div className="flex items-center gap-2">
          <Activity className="h-5 w-5 text-primary" />
          <span className="text-lg font-semibold tracking-tight">Pulse</span>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="ghost" asChild>
            <Link href="/login">Sign in</Link>
          </Button>
          <Button asChild>
            <Link href="/register">
              Get started
              <ArrowRight className="h-4 w-4" />
            </Link>
          </Button>
        </div>
      </header>

      <main className="flex flex-1 flex-col items-center justify-center px-6 py-20 text-center">
        <div className="animate-slide-up">
          <h1 className="max-w-2xl text-4xl font-semibold tracking-tight sm:text-5xl">
            Crypto market alerts that never sleep
          </h1>
          <p className="mx-auto mt-4 max-w-xl text-lg text-muted-foreground">
            Set a target price on any major asset and Pulse watches the market for you —
            live, continuous, and precise to the second.
          </p>
          <div className="mt-8 flex items-center justify-center gap-3">
            <Button size="lg" asChild>
              <Link href="/register">
                Create your first alert
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
            <Button size="lg" variant="outline" asChild>
              <Link href="/login">Sign in</Link>
            </Button>
          </div>
        </div>

        <div className="mt-20 grid w-full max-w-4xl gap-4 sm:grid-cols-3">
          {FEATURES.map((feature) => (
            <Card key={feature.title} className="text-left">
              <CardContent className="pt-6">
                <feature.icon className="h-5 w-5 text-primary" />
                <h3 className="mt-3 text-sm font-medium">{feature.title}</h3>
                <p className="mt-1 text-sm text-muted-foreground">{feature.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </main>
    </div>
  );
}