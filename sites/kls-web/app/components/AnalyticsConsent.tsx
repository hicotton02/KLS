"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

const STORAGE_KEY = "kls-analytics-consent";
type ConsentChoice = "granted" | "denied";
type AnalyticsChoice = ConsentChoice | "us-default" | "blocked" | null | undefined;
type AnalyticsWindow = Window & {
  [key: `ga-disable-${string}`]: boolean | undefined;
  dataLayer?: unknown[];
  gtag?: (...args: unknown[]) => void;
  __klsAnalyticsLoaded?: boolean;
};

function analyticsWindow() {
  const current = window as AnalyticsWindow;
  current.dataLayer ??= [];
  current.gtag ??= function gtag() {
    // Google consumes Arguments records, not rest-parameter arrays.
    // eslint-disable-next-line prefer-rest-params
    current.dataLayer?.push(arguments);
  };
  return current;
}

function setGoogleConsent(choice: ConsentChoice, adsEnabled: boolean) {
  const current = analyticsWindow();
  current.gtag?.("consent", "update", {
    analytics_storage: choice,
    ...(!adsEnabled ? { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" } : {}),
  });
}

function loadAnalytics(measurementId: string, adsEnabled: boolean) {
  const current = analyticsWindow();
  if (current.__klsAnalyticsLoaded) return;
  current.__klsAnalyticsLoaded = true;
  current.gtag?.("consent", "default", {
    analytics_storage: "granted",
    ...(!adsEnabled ? { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" } : {}),
  });
  current.gtag?.("js", new Date());
  current.gtag?.("config", measurementId, {
    send_page_view: false,
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
  });

  const script = document.createElement("script");
  script.async = true;
  script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(measurementId)}`;
  document.head.appendChild(script);
}

export function AnalyticsConsent({ measurementId, adsEnabled = false, usDefaultEnabled = false }: {
  measurementId: string;
  adsEnabled?: boolean;
  usDefaultEnabled?: boolean;
}) {
  const pathname = usePathname();
  const [choice, setChoice] = useState<AnalyticsChoice>(undefined);
  const [editing, setEditing] = useState(false);
  const analyticsOn = choice === "granted" || choice === "us-default";
  const showChoices = choice === null || editing;

  useEffect(() => {
    let storedChoice: ConsentChoice | null = null;
    try {
      const stored = window.localStorage.getItem(STORAGE_KEY);
      storedChoice = stored === "granted" || stored === "denied" ? stored : null;
    } catch {}
    const controller = new AbortController();
    let active = true;
    const timer = window.setTimeout(() => controller.abort(), 2000);
    async function resolveChoice(): Promise<AnalyticsChoice> {
      if ((navigator as Navigator & { globalPrivacyControl?: boolean }).globalPrivacyControl) return "blocked";
      if (!usDefaultEnabled || storedChoice === "denied") return storedChoice;
      try {
        const response = await fetch("/api/analytics-policy", { cache: "no-store", signal: controller.signal });
        if (!response.ok) return storedChoice;
        const policy = await response.json();
        if (policy?.blocked === true) return "blocked";
        if (storedChoice === null && policy?.us_default === true) return "us-default";
      } catch {
        // Without a confirmed U.S. result, honor the opt-in flow.
      }
      return storedChoice;
    }
    void resolveChoice().then((resolved) => {
      window.clearTimeout(timer);
      if (active) setChoice(resolved);
    });
    return () => {
      active = false;
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [usDefaultEnabled]);

  useEffect(() => {
    if (!analyticsOn || !measurementId) return;
    loadAnalytics(measurementId, adsEnabled);
    analyticsWindow().gtag?.("event", "page_view", {
      page_location: window.location.href,
      page_path: pathname,
      page_title: document.title,
    });
  }, [analyticsOn, measurementId, pathname, adsEnabled]);

  function saveChoice(nextChoice: ConsentChoice) {
    try {
      window.localStorage.setItem(STORAGE_KEY, nextChoice);
    } catch {
      // The current page still honors the choice when storage is unavailable.
    }
    const current = window as AnalyticsWindow;
    current[`ga-disable-${measurementId}`] = nextChoice === "denied";
    if (current.__klsAnalyticsLoaded) setGoogleConsent(nextChoice, adsEnabled);
    setChoice(nextChoice);
    setEditing(false);
  }

  if (choice === undefined || choice === "blocked") return null;

  return (
    <>
      <button className="privacy-choice-button" type="button" aria-expanded={showChoices}
        onClick={() => setEditing(!editing)}>
        Privacy choices
      </button>
      {showChoices ? (
        <section className="consent-banner" role="dialog" aria-label="Analytics privacy choice">
          <div>
            <strong>{choice === null ? "Help us improve the site?" : "Google Analytics"}</strong>
            <p>Analytics helps us see which pages are useful. We do not use it for targeted ads.</p>
            <Link href="/privacy">Read the privacy policy</Link>
          </div>
          <div className="consent-actions">
            <button type="button" onClick={() => saveChoice("denied")}>{analyticsOn ? "Turn off analytics" : "No thanks"}</button>
            <button className="consent-accept" type="button" onClick={() => saveChoice("granted")}>Allow analytics</button>
          </div>
        </section>
      ) : null}
    </>
  );
}
